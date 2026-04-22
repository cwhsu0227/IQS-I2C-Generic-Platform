/*
* This file contains all the necessary settings for the IQS391.
* It can be changed from the GUI or edited here.
* File:   IQS391_init.h
* Author: Azoteq
*/ 

#ifndef IQS391_INIT_H
#define IQS391_INIT_H

/* General Settings and Control */
/* Memory Map Position 0x2000 - 0x2003 */
#define SYSTEM_SETTINGS                          0x62
#define OVER_TEMPERATURE_SETTINGS                0x1C
#define SYSTEM_CONTROL                           0x00
#define HAPTIC_CONTROL                           0x00

/* H-Bridge Settings */
/* Memory Map Position 0x3000 - 0x3001 */
#define H_BRIDGE_SETUP_0                         0x0E
#define H_BRIDGE_SETUP_1                         0x35

/* Frequency Settings */
/* Memory Map Position 0x3002 - 0x3005 */
#define PWM_FREQUENCY_0                          0x20
#define PWM_FREQUENCY_1                          0x4E
#define LRA_FREQUENCY_0                          0xAA
#define LRA_FREQUENCY_1                          0x00

/* Auto Resonance Settings */
/* Memory Map Position 0x3006 - 0x3006 */
#define AUTO_RES_SETTINGS                        0x50

/* Drive Settings */
/* Memory Map Position 0x3007 - 0x3007 */
#define DRIVE_SETTINGS                           0xC0

#endif	/* IQS391_INIT_H */