/*
* This file contains all the necessary settings for the IQS377.
* It can be changed from the GUI or edited here.
* File:   IQS377_init.h
* Author: Azoteq
*/ 

#ifndef IQS377_INIT_H
#define IQS377_INIT_H

/* System config */
/* Memory Map Position 0x21 - 0x29 */
#define SYSTEM_CONFIG_0                          0x39
#define SYSTEM_CONFIG_1                          0x6A
#define NP_SAMPLING_RATE_0                       0x00
#define NP_SAMPLING_RATE_1                       0x00
#define LP_SAMPLING_RATE_0                       0x64
#define LP_SAMPLING_RATE_1                       0x00
#define TRANSACTION_TIMEOUT_0                    0xC8
#define TRANSACTION_TIMEOUT_1                    0x00
#define NP_TIMEOUT                               0x0C
#define LP_TIMEOUT                               0x14
#define NP_BETA                                  0x00
#define LP_BETA                                  0x00
#define NP_LTA_BETA                              0x08
#define LP_LTA_BETA                              0x06
#define EVENT_ENABLE                             0x00
#define OPEN_0                                   0x00
#define GPIO_MASK_0                              0x80
#define OPEN_1                                   0x00

/* CH0 Prox Settings */
/* Memory Map Position 0x30 - 0x37 */
#define CH0_SETTINGS                             0x0B
#define CH0_ATI_SETTINGS                         0x03
#define CH0_RX                                   0x01
#define CH0_TX                                   0x02
#define CH0_DIFF_TX                              0x00
#define OPEN_2                                   0x00
#define CH0_FRAC                                 0x7F
#define CH0_CONV_FREQ_PERIOD                     0x00
#define CH0_BASE_0                               0xFA
#define CH0_BASE_1                               0x00
#define CH0_TARGET_0                             0xFA
#define CH0_TARGET_1                             0x00
#define CH0_GAIN                                 0x21
#define OPEN_3                                   0x00
#define CH0_COMPENSATION_0                       0xFF
#define CH0_COMPENSATION_1                       0x13

/* CH1 Prox Settings */
/* Memory Map Position 0x40 - 0x47 */
#define CH1_SETTINGS                             0x00
#define CH1_ATI_SETTINGS                         0x07
#define CH1_RX                                   0x04
#define CH1_TX                                   0x04
#define CH1_DIFF_TX                              0x00
#define OPEN_4                                   0x00
#define CH1_FRAC                                 0x7F
#define CH1_CONV_FREQ_PERIOD                     0x07
#define CH1_BASE_0                               0x64
#define CH1_BASE_1                               0x00
#define CH1_TARGET_0                             0xF4
#define CH1_TARGET_1                             0x01
#define CH1_GAIN                                 0x3F
#define OPEN_5                                   0x00
#define CH1_COMPENSATION_0                       0x00
#define CH1_COMPENSATION_1                       0x00

/* CH0 UI Settings */
/* Memory Map Position 0x50 - 0x53 */
#define CH0_UI_SETTINGS                          0x01
#define OPEN_6                                   0x00
#define CH0_HALT_TIMEOUT                         0x14
#define CH0_ACTIVATION_TIMEOUT                   0x00
#define CH0_HALT_THRESHOLD                       0x0A
#define CH0_HALT_DEBOUNCE                        0x22
#define CH0_ACTIVATION_THRESHOLD                 0x64
#define CH0_ACTIVATION_HYSTERESIS                0x1E

/* CH1 UI Settings */
/* Memory Map Position 0x60 - 0x63 */
#define CH1_UI_SETTINGS                          0x00
#define OPEN_7                                   0x00
#define CH1_HALT_TIMEOUT                         0x14
#define CH1_ACTIVATION_TIMEOUT                   0x00
#define CH1_HALT_THRESHOLD                       0x0A
#define CH1_HALT_DEBOUNCE                        0x22
#define CH1_ACTIVATION_THRESHOLD                 0x64
#define CH1_ACTIVATION_HYSTERESIS                0x1E

/* Trigger Output Settings */
/* Memory Map Position 0x70 - 0x76 */
#define TRIGGER_CONFIG_0                         0x01
#define TRIGGER_CONFIG_1                         0x00
#define TRIGGER_THRESHOLD_0                      0x7F
#define TRIGGER_THRESHOLD_1                      0x00
#define HYSTERESIS_0                             0x14
#define HYSTERESIS_1                             0x00
#define RT_THRESHOLD_0                           0x14
#define RT_THRESHOLD_1                           0x00
#define LEVELS_0                                 0xFF
#define LEVELS_1                                 0x00
#define DELTA_MAX_0                              0xFF
#define DELTA_MAX_1                              0x00
#define ZERO_DELTA_0                             0xEE
#define ZERO_DELTA_1                             0xEE

#endif	/* IQS377_INIT_H */