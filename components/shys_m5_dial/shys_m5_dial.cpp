#include "esphome/core/log.h"
#include "shys_m5_dial.h"
#include "screensaver_clock.h"
#include "screensaver_digital_clock.h"

namespace esphome
{
    namespace shys_m5_dial
    {
        static const char *TAG = "shys_m5_dial";

        /**
         * @brief SETUP
         *
         * Initialisierung
         */
        void ShysM5Dial::setup()
        {
            ShysM5Dial::initDevice();
            ESP_LOGI("log", "%s", "M5 is initialized");
        }

        /**
         * @brief LOOP
         *
         * Standard Loop
         */
        void ShysM5Dial::loop()
        {
            M5.delay(1);
            M5Dial.update();
            esphome::delay(1);
            ShysM5Dial::doLoop();
            esphome::delay(1);
        }

        void ShysM5Dial::setScreensaver(std::string value) {
            ESP_LOGI("DEVICE", "setScreensaver %s", value.c_str());

            Screensaver *saver = nullptr;
            if (value == "clock") {
                saver = new ScreensaverClock();
            } else if (value == "digital_clock") {
                saver = new ScreensaverDigitalClock();
            }

            // local_time is often still null here: codegen calls setScreensaver
            // before setTimeComponent. setTimeComponent forwards the pointer.
            if (saver != nullptr) {
                saver->setLocalTime(this->local_time);
            }
            this->timedScreensaver = saver;
            this->m5DialDisplay->setScreensaver(saver);
        }

        void ShysM5Dial::setTimeComponent(esphome::time::RealTimeClock *clock) {
            this->local_time = clock;
            if (this->timedScreensaver != nullptr) {
                this->timedScreensaver->setLocalTime(clock);
            }
        }

        /**
         * @brief dump_config
         *
         * Ausgabe der aktuellen Konfiguration im Log nach Initialisierung
         */
        void ShysM5Dial::dump_config()
        {
            ESP_LOGCONFIG(TAG, "-----------------------------------");
            ESP_LOGCONFIG(TAG, "Shys M5 Dial");
            ESP_LOGCONFIG(TAG, "-----------------------------------");
        }

    }
}