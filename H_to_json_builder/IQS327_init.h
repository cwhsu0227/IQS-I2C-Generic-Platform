/*
* This file contains all the necessary settings for the IQS327.
* It can be changed from the GUI or edited here.
* File:   IQS327_init.h
* Author: Azoteq
*/ 

#ifndef IQS327_INIT_H
#define IQS327_INIT_H

/* System Settings */
/* Memory Map Position 0x20 - 0x26 */
#define SYSTEM_CONTROL_0                         0x00
#define SYSTEM_CONTROL_1                         0x00
#define NP_SAMPLING_RATE_0                       0x04
#define NP_SAMPLING_RATE_1                       0x00
#define LP_SAMPLING_RATE_0                       0x64
#define LP_SAMPLING_RATE_1                       0x00
#define TRANSACTION_TIMEOUT_0                    0xC8
#define TRANSACTION_TIMEOUT_1                    0x00
#define NP_TIMEOUT                               0x0C
#define LP_TIMEOUT                               0x14
#define BETA                                     0x12
#define LTA_BETA                                 0x68
#define EVENT_ENABLE                             0x19
#define OPEN_0                                   0x00
#define CHANNEL_ALLOCATION                       0x00

/* CH0 Prox Settings */
/* Memory Map Position 0x30 - 0x37 */
#define CH0_SETTINGS                             0x0B
#define CH0_ATI_SETTINGS                         0x00
#define CH0_RX                                   0x01
#define CH0_TX                                   0x02
#define CH0_DIFF_TX                              0x00
#define OPEN_1                                   0x00
#define CH0_FRAC                                 0x7F
#define CH0_CONV_FREQ_PERIOD                     0x00
#define CH0_BASE_0                               0xFA
#define CH0_BASE_1                               0x00
#define CH0_TARGET_0                             0xFA
#define CH0_TARGET_1                             0x00
#define CH0_GAIN                                 0x16
#define OPEN_2                                   0x00
#define CH0_COMPENSATION_0                       0xFF
#define CH0_COMPENSATION_1                       0x13

/* CH1 Prox Settings */
/* Memory Map Position 0x40 - 0x47 */
#define CH1_SETTINGS                             0x01
#define CH1_ATI_SETTINGS                         0x02
#define CH1_RX                                   0x04
#define CH1_TX                                   0x04
#define CH1_DIFF_TX                              0x00
#define OPEN_3                                   0x00
#define CH1_FRAC                                 0x7F
#define CH1_CONV_FREQ_PERIOD                     0x07
#define CH1_BASE_0                               0x64
#define CH1_BASE_1                               0x00
#define CH1_TARGET_0                             0xF4
#define CH1_TARGET_1                             0x01
#define CH1_GAIN                                 0x36
#define OPEN_4                                   0x00
#define CH1_COMPENSATION_0                       0x6F
#define CH1_COMPENSATION_1                       0x53

/* CH0 UI Settings */
/* Memory Map Position 0x50 - 0x53 */
#define CH0_UI_SETTINGS                          0x01
#define OPEN_5                                   0x00
#define CH0_HALT_TIMEOUT                         0x00
#define CH0_ACTIVATION_TIMEOUT                   0x00
#define CH0_HALT_THRESHOLD                       0x0A
#define CH0_HALT_DEBOUNCE                        0x22
#define CH0_ACTIVATION_THRESHOLD                 0x64
#define CH0_ACTIVATION_HYSTERESIS                0x1E

/* CH1 UI Settings */
/* Memory Map Position 0x60 - 0x63 */
#define CH1_UI_SETTINGS                          0x00
#define OPEN_6                                   0x00
#define CH1_HALT_TIMEOUT                         0x14
#define CH1_ACTIVATION_TIMEOUT                   0x00
#define CH1_HALT_THRESHOLD                       0x0A
#define CH1_HALT_DEBOUNCE                        0x22
#define CH1_ACTIVATION_THRESHOLD                 0x64
#define CH1_ACTIVATION_HYSTERESIS                0x1E

/* Trigger Output Settings */
/* Memory Map Position 0x70 - 0x73 */
#define LEVELS_0                                 0xFF
#define LEVELS_1                                 0x00
#define DEAD_ZONE_0                              0x99
#define DEAD_ZONE_1                              0x19
#define DELTA_MAX_0                              0xFE
#define DELTA_MAX_1                              0x00
#define ZERO_DELTA_0                             0x05
#define ZERO_DELTA_1                             0x00

#endif	/* IQS327_INIT_H */