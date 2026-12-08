#pragma once
#include <cstdio>
#include "screensaver.h"

namespace esphome
{
    namespace shys_m5_dial
    {
        class ScreensaverDigitalClock: public esphome::shys_m5_dial::Screensaver {
            protected:
                esphome::time::RealTimeClock* localTime = nullptr;

                uint8_t lastHour = 255;
                uint8_t lastMinute = 255;
                bool showingPlaceholder = false;
                bool loggedTimeUnavailable = false;

                static const char *weekdayName(uint8_t dayOfWeek) {
                    static const char *names[] = {"", "Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"};
                    if (dayOfWeek >= 1 && dayOfWeek <= 7) {
                        return names[dayOfWeek];
                    }
                    return "---";
                }

                static const char *monthName(uint8_t month) {
                    static const char *names[] = {
                        "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
                        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
                    };
                    if (month >= 1 && month <= 12) {
                        return names[month];
                    }
                    return "---";
                }

                // Null until setLocalTime(), and invalid until the time component has synced.
                // now() on a null clock crashes inside RealTimeClock::now().
                bool readTime(esphome::ESPTime &out) {
                    if (this->localTime == nullptr) {
                        return false;
                    }
                    out = this->localTime->now();
                    return out.is_valid();
                }

                void paint(M5DialDisplay &display, const char *timeText, const char *dateText) {
                    LovyanGFX *gfx = display.getGfx();
                    int x = display.getWidth() / 2;
                    int y = display.getHeight() / 2;

                    gfx->startWrite();
                    display.clear(BLACK);
                    gfx->setTextColor(WHITE, BLACK);
                    gfx->setTextDatum(middle_center);

                    display.setFontByName("FreeMonoBold24pt7b");
                    display.setFontsize(1);
                    gfx->drawString(timeText, x, y - 18);

                    if (dateText != nullptr && dateText[0] != '\0') {
                        display.setFontByName("FreeSans12pt7b");
                        display.setFontsize(1);
                        gfx->drawString(dateText, x, y + 34);
                    }
                    gfx->endWrite();
                }

                void showPlaceholder(M5DialDisplay &display) {
                    if (!this->loggedTimeUnavailable) {
                        ESP_LOGW("DISPLAY", "Digital clock screensaver has no valid time yet");
                        this->loggedTimeUnavailable = true;
                    }
                    this->paint(display, "--:--", "");
                }

                void showTime(M5DialDisplay &display, const esphome::ESPTime &now) {
                    char timeText[6];
                    char dateText[16];
                    snprintf(timeText, sizeof(timeText), "%02u:%02u", now.hour, now.minute);
                    snprintf(dateText, sizeof(dateText), "%s %u %s",
                             weekdayName(now.day_of_week),
                             now.day_of_month,
                             monthName(now.month));
                    this->paint(display, timeText, dateText);
                    this->lastHour = now.hour;
                    this->lastMinute = now.minute;
                }

            public:
                void show(M5DialDisplay &display, bool init) override {
                    esphome::ESPTime now;
                    if (!this->readTime(now)) {
                        if (init || !this->showingPlaceholder) {
                            this->showPlaceholder(display);
                            this->showingPlaceholder = true;
                            this->lastHour = 255;
                            this->lastMinute = 255;
                        }
                        return;
                    }

                    // Once a minute, plus the first frame and the frame after time syncs.
                    if (!init && !this->showingPlaceholder &&
                        now.hour == this->lastHour && now.minute == this->lastMinute) {
                        return;
                    }

                    this->showingPlaceholder = false;
                    this->showTime(display, now);
                }

                void setLocalTime(esphome::time::RealTimeClock *time_comp) override {
                    this->localTime = time_comp;
                    this->loggedTimeUnavailable = false;
                }
        };
    }
}
