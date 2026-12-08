#pragma once
#include <cmath>
#include "screensaver.h"

namespace esphome
{
    namespace shys_m5_dial
    {
        class ScreensaverClock: public esphome::shys_m5_dial::Screensaver {
            protected:
                esphome::time::RealTimeClock* localTime = nullptr;

                uint8_t lastHr  = 255;
                uint8_t lastMin = 255;
                uint8_t lastSec = 255;
                bool showingPlaceholder = false;
                bool loggedTimeUnavailable = false;

                // Null until setLocalTime(), and invalid until the time component has synced.
                // now() on a null clock crashes inside RealTimeClock::now() (virtual timestamp_now()).
                bool readTime(uint8_t &hour, uint8_t &minute, uint8_t &second) {
                    if (this->localTime == nullptr) {
                        return false;
                    }

                    auto now = this->localTime->now();
                    if (!now.is_valid()) {
                        return false;
                    }

                    hour = now.hour;
                    minute = now.minute;
                    second = now.second;
                    return true;
                }

                void showClock(M5DialDisplay& display){
                    display.clear(BLACK);

                    for(int i=1;i<=12;i++){
                        int degree = i*30;
                        coord c1 = display.getColorCoord(i%3?117:112, degree);
                        coord c2 = display.getColorCoord(120, degree-(i%3?1:4));
                        coord c3 = display.getColorCoord(120, degree+(i%3?1:4));

                        display.getGfx()->fillTriangle(c1.x, c1.y, c2.x, c2.y, c3.x, c3.y, WHITE);
                    }
                }

                void showPlaceholder(M5DialDisplay& display){
                    int x = display.getWidth()/2;
                    int y = display.getHeight()/2;

                    if (!this->loggedTimeUnavailable) {
                        ESP_LOGW("DISPLAY", "Clock screensaver has no valid time yet");
                        this->loggedTimeUnavailable = true;
                    }

                    display.getGfx()->setTextColor(WHITE, BLACK);
                    display.getGfx()->setTextDatum(middle_center);
                    display.getGfx()->setFont(FF_DEFAULT);
                    display.setFontsize(2);
                    display.getGfx()->drawString("--:--", x, y);
                }

                void refreshClock(M5DialDisplay& display, uint8_t hour, uint8_t minute, uint8_t second){
                    int x = display.getWidth()/2;
                    int y = display.getHeight()/2;

                    if(lastHr != hour){
                        display.getGfx()->fillCircle(x, y, 110, BLACK);
                        lastHr  = 255;
                        lastMin = 255;
                        lastSec = 255;
                    }

                    this->paintHourHand(display, hour, minute);
                    this->paintMinuteHand(display, minute);
                    this->paintSecondHand(display, second);

                    display.getGfx()->fillCircle(x, y, 5, WHITE);
                }

                void paintHourHand(M5DialDisplay& display, uint8_t hour, uint8_t minute){
                    if(lastHr != hour || lastMin != minute){
                        if(lastHr <= 23 && lastMin <= 59){
                            int degree = 180 - (lastHr * 360 / 12);
                            degree = degree - (round(lastMin/12) * 360 / 60);
                            paintHand(display, degree, 32, 70, BLACK);
                        }
                    }

                    int degree = 180 - (hour * 360 / 12);
                    degree = degree - (round(minute/12) * 360 / 60);
                    paintHand(display, degree, 30, 70, WHITE);

                    lastHr = hour;
                }

                void paintMinuteHand(M5DialDisplay& display, uint8_t minute){
                    if(lastMin != minute){
                        if(lastMin <= 59){
                            int degree = 180 - (lastMin * 360 / 60);
                            paintHand(display, degree, 22, 95, BLACK);
                        }
                    }

                    int degree = 180 - (minute * 360 / 60);
                    paintHand(display, degree, 20, 95, WHITE);

                    lastMin = minute;
                }

                void paintSecondHand(M5DialDisplay& display, uint8_t second){
                    if(lastSec != second){
                        if(lastSec <= 59){
                            int degree = 180 - (lastSec * 360 / 60);
                            paintHand(display, degree, 2, 105, BLACK);
                        }
                    }

                    int degree = 180 - (second * 360 / 60);
                    paintHand(display, degree, 1, 105, RED);

                    lastSec = second;
                }

                void paintHand(M5DialDisplay& display, int degree, int width, int length, uint16_t color){
                        coord c1 = display.getColorCoord(length, degree);
                        coord c2 = display.getColorCoord(4, degree - width);
                        coord c3 = display.getColorCoord(4, degree + width);

                        display.getGfx()->fillTriangle(c1.x, c1.y, c2.x, c2.y, c3.x, c3.y, color);
                }

            public:
                void show(M5DialDisplay& display, bool init) override {
                    if(init){
                        showClock(display);
                        this->lastHr = 255;
                        this->lastMin = 255;
                        this->lastSec = 255;
                        this->showingPlaceholder = false;
                    }

                    uint8_t hour = 0;
                    uint8_t minute = 0;
                    uint8_t second = 0;
                    if(!this->readTime(hour, minute, second)){
                        if(!this->showingPlaceholder){
                            this->showPlaceholder(display);
                            this->showingPlaceholder = true;
                        }
                        return;
                    }

                    if(this->showingPlaceholder){
                        int x = display.getWidth()/2;
                        int y = display.getHeight()/2;
                        display.getGfx()->fillCircle(x, y, 110, BLACK);
                        this->lastHr = 255;
                        this->lastMin = 255;
                        this->lastSec = 255;
                        this->showingPlaceholder = false;
                    }

                    refreshClock(display, hour, minute, second);
                }

                void setLocalTime(esphome::time::RealTimeClock* time_comp) override {
                    this->localTime = time_comp;
                    this->loggedTimeUnavailable = false;
                }

        };

    }
}
