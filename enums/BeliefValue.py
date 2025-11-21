from enum import Enum
class BeliefValue(Enum):
    USER_ENTERED = 1
    USER_EXITED = 2
    USER_PRESENT = 3
    USER_ABSENT = 4

    LIGHT_ON = 5
    LIGHT_OFF = 6
    FAN_ON = 7
    FAN_OFF = 8
    AC_ON = 9
    AC_OFF = 10
    HEATER_ON = 11
    HEATER_OFF = 12