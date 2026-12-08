#pragma once
#include "m5dial_display.h"

namespace esphome
{
    namespace time {
        class RealTimeClock;
    }

    namespace shys_m5_dial
    {
        class M5DialDisplay;
        class Screensaver {
            protected:

            public:
                virtual void show(M5DialDisplay& display, bool init) = 0;

                // Codegen calls setScreensaver before setTimeComponent, so the
                // active saver keeps this and receives the clock afterwards.
                // The default does nothing for savers that do not show the time.
                virtual void setLocalTime(esphome::time::RealTimeClock *) {}
        };

    }
}