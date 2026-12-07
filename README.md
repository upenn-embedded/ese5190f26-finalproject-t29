# Final Project

**Team Number: T29**

**Team Name: YELLOW DUCK**

| Team Member Name | Email Address                    |
| ---------------- | -------------------------------- |
| [Zichao Di]      | [zhichaod@engineering.upenn.edu] |
| [Lingran Zhang]  | [lingranz@engineering.upenn.edu] |
| [Yixuan Ji]      | [ji6@engineering.upenn.edu]      |

**GitHub Repository URL:** [Yellow Duck Robot Repository](https://github.com/upenn-embedded/ese5190f26-finalproject-t29)

**GitHub Pages Website URL:** [Yellow Duck Robot Final Project Website](https://upenn-embedded.github.io/ese5190f26-finalproject-t29/)

> **Final design update (December 5, 2026):** The final prototype uses a Radxa 3E for AI model inference and an ATmega328-series AVR for low-level control. The latest team evidence identifies the LSM6DSV IMU, BH1750 digital light sensor, VL53L5CX ToF sensor, and serial bus servos in the robot. The Sharp GP2Y0A21YK0F analog-input model evaluation is complete, using the recorded ToF trace and nominal ADC conversion. The team reports that subsequent Sharp hardware acceptance and the analog-input requirement passed. The application-controlled LED remains pending hardware validation. The robot supports standing, walking, sitting, standing up, and object pickup, with a browser-based control and monitoring dashboard. See the Final Report for the quantitative results and remaining limitations. Earlier proposal, sprint and MVP records retain their historical scope.

## Final Project Proposal

> **Historical design note:** At the proposal/MVP planning stage, the original light-based stop/resume and status-indicator functions were replaced in the plan by VL53L5CX ToF obstacle detection and a sit-to-stand motion goal. This plan was subsequently revised. Sections 3, 5, and 6 below describe the revised architecture and requirement targets; the other proposal subsections retain the earlier design targets. See the Final Report for the latest implementation and validation status.

### 1. Abstract

This project develops a minimum viable yellow duck robot that can walk continuously using ten leg servos, stop safely when a VL53L5CX time-of-flight (ToF) sensor detects an obstacle closer than 0.3 m, and perform stable sitting and standing transitions. Each leg has five actuated degrees of freedom: hip roll, hip pitch, knee pitch, ankle pitch, and ankle roll. A BNO085 inertial measurement unit (IMU) monitors the robot's attitude and prevents unsafe motion after excessive tilting or a communication failure.

The project is planned to use bare-metal, register-level C on an ATmega328PB. The HAT and servo controller will be limited to power distribution, interface expansion, level shifting, and low-level communication. All application-level decisions will be made by the ATmega328PB.

Future advanced versions may add a Radxa Zero 3W single-board computer, based on the RK3566 processor, as an upper-level edge-computing platform for vision, audio, networking, and higher-level decision making.

### 2. Motivation

This project was inspired by a recently released Hugging Face video of a yellow duck robot. We find the combination of a playful character form with bipedal robotics especially engaging. The reference project has made selected resources openly available, which helps us understand its implementation direction. However, fully reproducing the complete system remains challenging because it combines mechanical design, coordinated multi-servo control, sensing, and software deployment.

We therefore begin with a verifiable and achievable baseline: a yellow duck robot that can stand stably and walk. A VL53L5CX ToF sensor, BNO085, and safety state machine are planned to support obstacle stopping and attitude protection. Stable sitting and standing transitions are also a design objective. If sufficient time remains after the baseline is complete, we will incrementally add advanced capabilities such as audio interaction.

#### Core Features

- Ten-servo biped walking: five active joints per leg
- VL53L5CX ToF ranging for obstacle detection and safe stopping below 0.3 m
- BNO085 attitude monitoring and fall protection
- Stable sitting and standing transitions
- Bare-metal state machine, timers, interrupts, and sensor communication
- Safe stopping at a stable double-support posture

### 3. System Block Diagram

The diagram distinguishes the reported final architecture from the Sharp analog sensing interface (subsequently accepted, as reported by the team) and planned LED output (dashed connection). The exact board-level sensor routing and power wiring have not been independently verified against a schematic.

```mermaid
flowchart LR
    HOST["Radxa 3E (Linux Host)<br/>AI Model Inference<br/>Joint Target Generation"]

    MCU["AVR ATmega328 Series<br/>Bare-metal C<br/>Sensor Acquisition<br/>Motion Control and Safety"]

    IMU["LSM6DSV IMU"]
    LIGHT["BH1750<br/>Digital Light Sensor"]
    TOF["VL53L5CX<br/>Digital ToF Sensor"]
    IR["Sharp GP2Y0A21YK0F<br/>Analog Sensor"]

    HAT["HAT / Servo Interface"]
    SERVO["10 Leg Servos<br/>5 per Leg"]
    LED["Planned LED Indicator<br/>2-second Illumination"]
    POWER["Battery / Power Board"]

    HOST <-->|SPI| MCU
    IMU -->|I2C / attitude feedback| HOST
    LIGHT -->|I2C bus 5| HOST
    TOF -->|Range feedback; wiring TBD| HOST
    IR -->|Analog Voltage / ADC| MCU

    MCU <-->|USART / Half-duplex| HAT
    HAT <--> SERVO
    MCU -.->|Planned GPIO Control| LED

    POWER -.-> HAT
    POWER -.->|Regulated Power| MCU
    POWER -.->|Regulated Power| HOST
    POWER -.->|5 V Regulated Supply| IR
```

| Component | Function | Interface |
|---|---|---|
| AVR ATmega328 Series MCU | Runs bare-metal register-level C for sensor acquisition, low-level servo control, communication, feedback, and safety monitoring. | SPI, I2C, ADC, USART, LED control signal |
| Radxa 3E (Linux Host) | Runs the AI motion policy, processes robot feedback, and generates joint position targets because the ATmega328 cannot run the model at the required speed. | SPI to AVR MCU |
| Ten leg servos, five per leg | Provide coordinated hip, knee, and ankle movements for standing, walking, sitting, and returning to the standing position. | USART-based half-duplex serial bus |
| LSM6DSV IMU | Measures acceleration and angular velocity for attitude estimation and inclination safety monitoring. | I2C |
| BH1750 Digital Light Sensor | Measures ambient light intensity and provides digital light intensity readings. | I2C |
| VL53L5CX ToF Sensor | Provides digital obstacle-distance readings in the latest logs; calibrated reference-distance and obstacle-stop validation remain outstanding. | Ranging feedback; exact wiring to be confirmed |
| Sharp GP2Y0A21YK0F Infrared Distance Sensor | Analog input for obstacle-distance measurement; subsequent hardware acceptance passed (team-reported). | Analog voltage output to MCU ADC |
| LED Status Indicator (planned) | Intended to illuminate for 2 seconds after HOME; not fitted or driven in the latest evidence. | Planned GPIO control |
| HAT / Servo Interface | Provides the hardware interface between the AVR microcontroller and the serial bus servos. | Half-duplex serial communication |
| Battery / Power Board | Supplies electrical power to the control system, sensors, and servo system. | Power distribution and voltage regulation |

### 4. Design Sketches

<p align="center">
  <img src="images/yellow_duck_overall_assembly.png" alt="Overall yellow duck robot assembly" width="280">
  <img src="images/yellow_duck_exploded_view.png" alt="Exploded yellow duck robot view" width="280">
</p>
<p align="center"><em>Overall assembly (left) and exploded view (right).</em></p>

#### Ten-Servo Leg Layout

The two legs use ten servos in total: five active joints per leg.

<div align="center">
<table style="display: inline-table; width: auto; max-width: 100%; text-align: left;">
  <thead>
    <tr>
      <th>Servo</th>
      <th>Mechanical Role</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Left hip roll servo</td>
      <td>Tilts the pelvis laterally and transfers the center of mass toward the left foot</td>
    </tr>
    <tr>
      <td>Left hip pitch servo</td>
      <td>Moves the left thigh forward and backward</td>
    </tr>
    <tr>
      <td>Left knee pitch servo</td>
      <td>Bends the leg to provide foot clearance during swing</td>
    </tr>
    <tr>
      <td>Left ankle pitch servo</td>
      <td>Levels the left foot for landing and push-off</td>
    </tr>
    <tr>
      <td>Left ankle roll servo</td>
      <td>Maintains lateral foot contact during weight transfer</td>
    </tr>
    <tr>
      <td>Right hip roll servo</td>
      <td>Tilts the pelvis laterally and transfers the center of mass toward the right foot</td>
    </tr>
    <tr>
      <td>Right hip pitch servo</td>
      <td>Moves the right thigh forward and backward</td>
    </tr>
    <tr>
      <td>Right knee pitch servo</td>
      <td>Bends the leg to provide foot clearance during swing</td>
    </tr>
    <tr>
      <td>Right ankle pitch servo</td>
      <td>Levels the right foot for landing and push-off</td>
    </tr>
    <tr>
      <td>Right ankle roll servo</td>
      <td>Maintains lateral foot contact during weight transfer</td>
    </tr>
  </tbody>
</table>
</div>

<p align="center"><img src="images/ten_servo_leg_layout_en.png" alt="Ten-servo leg layout" width="600"></p>

#### Walking Cycle

1. Lean the pelvis to the left using the hip-roll joints and transfer the center of mass onto the left foot.
2. Flex the right knee, swing the right hip forward, and level the right foot with the ankle joints.
3. Extend the right knee and return the pelvis toward the center so the right foot lands in double support.
4. Lean the pelvis to the right and transfer the center of mass onto the right foot.
5. Flex the left knee, swing the left hip forward, and level the left foot with the ankle joints.
6. Extend the left knee and return the pelvis toward the center so the left foot lands and the cycle repeats.

The first tuning objective is reliable center-of-mass transfer. Stride length should remain small until the robot can repeatedly shift its weight without falling.

#### ToF Obstacle Detection and Safe Stop

The VL53L5CX ToF module is planned to measure the distance to obstacles in front of the robot. Its mounting position, host interface, ranging configuration, and actual circuit connections will be documented once confirmed.

When a valid obstacle distance is below 0.3 m, the robot shall initiate a safe stop. The gait controller should avoid starting another step and reach a stable double-support posture if safe to do so. The stop must prevent contact with the obstacle. Automatic resumption is not part of the revised requirement.

#### Sitting and Standing Motion

The robot shall complete at least three consecutive standing-to-sitting-to-standing cycles using coordinated leg-servo motion, without falling or requiring external support. Joint trajectories and timing will be tuned and validated on the physical robot.

#### BNO085 Attitude Protection

The IMU is used for monitoring and safety rather than complex dynamic balance.

<div align="center">
<table style="display: inline-table; width: auto; max-width: 100%; text-align: left;">
  <thead>
    <tr>
      <th>Condition</th>
      <th>Initial Threshold</th>
      <th>Response</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Normal</td>
      <td>Absolute roll and pitch below 15 degrees</td>
      <td>Continue walking</td>
    </tr>
    <tr>
      <td>Warning</td>
      <td>Absolute roll or pitch between 15 and 25 degrees</td>
      <td>Reduce stride and stop after the current half-step</td>
    </tr>
    <tr>
      <td>Fall</td>
      <td>Absolute roll or pitch above 25 degrees</td>
      <td>Enter <code>FALL</code> and stop gait generation</td>
    </tr>
    <tr>
      <td>Recovery</td>
      <td>Absolute roll and pitch below 10 degrees for 1 second</td>
      <td>Permit re-standing</td>
    </tr>
  </tbody>
</table>
</div>

The BNO085 should be read at 25-50 Hz. Thresholds must be tuned experimentally after the final mechanical structure is assembled. A BNO085 timeout or communication failure must prohibit walking.

#### Operating State Machine

<div align="center">
<table style="display: inline-table; width: auto; max-width: 100%; text-align: left;">
  <thead>
    <tr>
      <th>State</th>
      <th>Behavior</th>
      <th>Exit Condition</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>BOOT</code></td>
      <td>Initialize clocks, GPIO, timers, and communication interfaces</td>
      <td>Initialization complete</td>
    </tr>
    <tr>
      <td><code>SELF_TEST</code></td>
      <td>Check the BNO085, ToF ranging interface, and all ten servos</td>
      <td>All checks pass, otherwise <code>ERROR</code></td>
    </tr>
    <tr>
      <td><code>STAND</code></td>
      <td>Move smoothly to a neutral standing pose over 2-3 seconds</td>
      <td>Stable posture confirmed</td>
    </tr>
    <tr>
      <td><code>WALKING</code></td>
      <td>Execute the keyframe gait while obstacle distance and attitude conditions are safe</td>
      <td>Obstacle closer than 0.3 m, fall, or fault detected</td>
    </tr>
    <tr>
      <td><code>FINISH_STEP</code></td>
      <td>Complete the current half-step and return to double support</td>
      <td>Neutral pose reached</td>
    </tr>
    <tr>
      <td><code>STOPPED</code></td>
      <td>Hold a safe standing pose</td>
      <td>New motion command and safe conditions (restart policy to be confirmed)</td>
    </tr>
    <tr>
      <td><code>FALL</code></td>
      <td>Stop gait generation</td>
      <td>Manual restoration and safety reconfirmation</td>
    </tr>
    <tr>
      <td><code>ERROR</code></td>
      <td>Prohibit walking until the fault is cleared</td>
      <td>Fault cleared and system reinitialized</td>
    </tr>
  </tbody>
</table>
</div>

The main transition sequence is:

```text
BOOT -> SELF_TEST -> STAND -> WALKING
WALKING -> obstacle distance < 0.3 m -> FINISH_STEP -> STOPPED
STAND -> sitting transition -> seated pose -> standing transition -> STAND
Any motion state -> excessive tilt or communication fault -> FALL / ERROR
```

#### Firmware Architecture

Long blocking delays must not be used. A timer-driven scheduler coordinates all periodic tasks.

<div align="center">
<table style="display: inline-table; width: auto; max-width: 100%; text-align: left;">
  <thead>
    <tr>
      <th>Module</th>
      <th>Responsibility</th>
      <th>Nominal Rate</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>timer.c</code></td>
      <td>1 ms system tick and scheduler timing</td>
      <td>1 kHz</td>
    </tr>
    <tr>
      <td><code>servo_bus.c</code></td>
      <td>Servo position, speed, and status exchange</td>
      <td>50 Hz</td>
    </tr>
    <tr>
      <td><code>gait.c</code></td>
      <td>Keyframes, interpolation, gait phase, and safe stopping</td>
      <td>50 Hz</td>
    </tr>
    <tr>
      <td>ToF ranging interface (planned)</td>
      <td>Acquire and validate obstacle distance readings</td>
      <td>To be determined</td>
    </tr>
    <tr>
      <td>Obstacle-stop logic (planned)</td>
      <td>Evaluate valid range data against the 0.3 m stop threshold</td>
      <td>To be determined</td>
    </tr>
    <tr>
      <td><code>bno085.c</code></td>
      <td>Attitude acquisition, timeout handling, and recovery checks</td>
      <td>25-50 Hz</td>
    </tr>
    <tr>
      <td><code>state_machine.c</code></td>
      <td>State transitions and safety coordination</td>
      <td>50 Hz</td>
    </tr>
  </tbody>
</table>
</div>

Suggested source layout (ToF host implementation and module filenames to be confirmed):

```text
main.c
system_init.c
timer.c
bno085.c
servo_bus.c
gait.c
state_machine.c
fault.c
config.h
```

For PWM servos, timer compare interrupts should generate or schedule the output pulses. For bus servos, the timer scheduler should trigger periodic command updates.

#### Course Requirement Mapping

<div align="center">
<table style="display: inline-table; width: auto; max-width: 100%; text-align: left;">
  <thead>
    <tr>
      <th>Requirement</th>
      <th>Project Implementation</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>At least two input devices</td>
      <td>BNO085 IMU and VL53L5CX ToF module</td>
    </tr>
    <tr>
      <td>At least one analog input</td>
      <td>Sharp analog input: model evaluation complete and subsequent hardware acceptance passed (team-reported; Section 4).</td>
    </tr>
    <tr>
      <td>At least two output device classes</td>
      <td>Ten-servo motion system; a second output device class must still be identified and validated</td>
    </tr>
    <tr>
      <td>I2C or SPI peripheral</td>
      <td>BNO085, with SPI preferred; ToF host interface to be confirmed</td>
    </tr>
    <tr>
      <td>Bare-metal register-level C</td>
      <td>Direct configuration of GPIO, timers, interrupts, and communication peripherals; ADC conversion model evaluated; subsequent analog hardware acceptance passed (team-reported)</td>
    </tr>
    <tr>
      <td>Integrated system</td>
      <td>Mechanical biped, servos, power, HAT, sensors, state machine, and safety logic</td>
    </tr>
  </tbody>
</table>
</div>

The revised design targets at least three technical topics (implementation and validation pending):

- **Timers:** 1 ms system tick, 20 ms servo update, gait phase timing, and coordinated posture transitions.
- **Interrupts:** timer compare and optional servo receive interrupts.
- **Noise filtering and signal conditioning:** ToF range validity checks and attitude smoothing (planned; verify actual filtering implementation).

Timer frequencies and interrupt response should be verified with a logic analyzer or diagnostic GPIO pulse. ToF distance readings should be compared with measured reference distances, and any filtering should be validated using recorded data.

### 5. SRS — Software Requirements Specification

The current software requirements are numbered consecutively. SRS-05 now specifies BH1750 acquisition and SRS-06 specifies LED timing. The historical MVP SRS-05 referred to ToF obstacle stopping and is retained in the MVP review only.

<div align="center">
<table style="display: inline-table; width: auto; max-width: 100%; text-align: left;">
  <thead>
    <tr>
      <th>ID</th>
      <th>Requirement</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>SRS-01</td>
      <td>The system shall complete its startup self-test and reach a standing pose within 5 seconds after power-on.</td>
    </tr>
    <tr>
      <td>SRS-02</td>
      <td>The system shall acquire acceleration and angular velocity data from the LSM6DSV IMU and update the robot's attitude estimation at a rate of no less than 25 Hz.</td>
    </tr>
    <tr>
      <td>SRS-03</td>
      <td>If the robot's estimated inclination relative to the upright orientation exceeds 20 degrees, the system shall stop gait generation within 200 ms.</td>
    </tr>
    <tr>
      <td>SRS-04</td>
      <td>The MuJoCo simulation shall support keyboard-controlled forward, backward, and turning movements of the virtual robot.</td>
    </tr>
    <tr>
      <td>SRS-05</td>
      <td>The system shall acquire ambient light intensity readings from the BH1750 sensor through I2C.</td>
    </tr>
    <tr>
      <td>SRS-06</td>
      <td>Each time the robot returns to its initial state, the system shall turn on the LED for 2 seconds and then automatically turn it off.</td>
    </tr>
  </tbody>
</table>
</div>

### 6. HRS — Hardware Requirements Specification

The current hardware requirements are numbered consecutively. The specified devices for the analog-input and second-output requirements are the Sharp GP2Y0A21YK0F sensor and the LED, respectively. The Sharp analog-response model evaluation is complete and the team reports passing subsequent hardware acceptance. LED implementation remains unverified. Their validation status is documented in the Final Report.

<div align="center">
<table style="display: inline-table; width: auto; max-width: 100%; text-align: left;">
  <thead>
    <tr>
      <th>ID</th>
      <th>Requirement</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>HRS-01</td>
      <td>The mechanical design shall define mounting positions for all ten leg servos, with five actuated joints per leg covering hip, knee, and ankle motion.</td>
    </tr>
    <tr>
      <td>HRS-02</td>
      <td>Simultaneous motion of all ten servos shall not reset the MCU or cause a sustained loss of sensor communication.</td>
    </tr>
    <tr>
      <td>HRS-03</td>
      <td>The robot shall complete at least 10 consecutive steps on a level surface using all ten leg servos.</td>
    </tr>
    <tr>
      <td>HRS-04</td>
      <td>The stopped robot shall remain in double support for 30 seconds without falling.</td>
    </tr>
    <tr>
      <td>HRS-05</td>
      <td>The Sharp GP2Y0A21YK0F infrared distance sensor shall operate from a regulated 5 V supply and provide an analog voltage output to the MCU's ADC. After calibration, the estimated obstacle distances at reference distances of 0.20 m, 0.40 m, and 0.60 m shall have an absolute measurement error no greater than 0.05 m at each distance.</td>
    </tr>
    <tr>
      <td>HRS-06</td>
      <td>The BH1750 ambient light sensor shall communicate with the control system through I2C and produce a lower measured light intensity under a covered condition than under an uncovered condition.</td>
    </tr>
    <tr>
      <td>HRS-07</td>
      <td>The LED shall be electrically connected to the control system and provide a visible indication when the robot returns to its initial state.</td>
    </tr>
  </tbody>
</table>
</div>

### 7. Bill of Materials (BOM)

[Project BOM spreadsheet](https://github.com/upenn-embedded/ese5190f26-finalproject-t29/blob/main/BOM.xlsx)

### 8. Final Demo

<div align="center">
<table style="display: inline-table; width: auto; max-width: 100%; text-align: left;">
  <thead>
    <tr>
      <th>Test</th>
      <th>Procedure</th>
      <th>Acceptance Criterion</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Standing</td>
      <td>Enter <code>STAND</code> and record the robot</td>
      <td>No fall for 30 seconds</td>
    </tr>
    <tr>
      <td>Walking</td>
      <td>Mark the start position and count steps</td>
      <td>At least 10 consecutive steps or 0.5 m travel</td>
    </tr>
    <tr>
      <td>Obstacle stop</td>
      <td>Place an obstacle in the robot’s walking path and record the measured range and stopping behavior</td>
      <td>The robot initiates a safe stop when the measured obstacle distance is below 0.3 m and stops without collision</td>
    </tr>
    <tr>
      <td>Sitting and standing</td>
      <td>Command the robot to repeatedly sit down from a standing pose and return to standing; record the number of consecutive successful cycles</td>
      <td>Completes at least 3 consecutive sitting-and-standing cycles without falling or external support</td>
    </tr>
    <tr>
      <td>Fall protection</td>
      <td>Tilt the robot beyond the configured threshold</td>
      <td>Gait stops within 200 ms</td>
    </tr>
    <tr>
      <td>Power integrity</td>
      <td>Run all ten servos for 5 minutes</td>
      <td>No MCU reset or sustained communication loss</td>
    </tr>
  </tbody>
</table>
</div>

#### Demonstration Sequence

1. Power on and complete system initialization.
2. The robot moves smoothly into its standing pose.
3. Command the robot to walk and demonstrate continuous steps.
4. Place an obstacle in its path and demonstrate safe stopping when the ToF reading is below 0.3 m.
5. Demonstrate at least three consecutive sitting-and-standing cycles without falling or external support.
6. Demonstrate attitude protection by safely tilting the supported robot beyond the configured fall threshold and verifying that gait generation stops.

#### Key Risks and Mitigations

<div align="center">
<table style="display: inline-table; width: auto; max-width: 100%; text-align: left;">
  <thead>
    <tr>
      <th>Risk</th>
      <th>Mitigation</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Ten active joints cause gait coupling or mechanical interference</td>
      <td>Start with small joint ranges, tune one leg phase at a time, and enforce joint limits in firmware</td>
    </tr>
    <tr>
      <td>Knee or ankle joints back-drive under load</td>
      <td>Use rigid mechanical stops where needed and hold safe support poses with active servo torque</td>
    </tr>
    <tr>
      <td>Invalid or noisy ToF readings cause missed obstacles or false stops</td>
      <td>Validate range measurements against reference distances and test the stop decision around the 0.3 m threshold</td>
    </tr>
    <tr>
      <td>Immediate stopping causes a fall</td>
      <td>Complete the current half-step unless an attitude fault requires an emergency stop</td>
    </tr>
    <tr>
      <td>Servo startup current resets the MCU</td>
      <td>Separate servo and logic rails as appropriate, use a common ground, add bulk capacitance, and limit simultaneous acceleration</td>
    </tr>
    <tr>
      <td>BNO085 communication fails</td>
      <td>Prefer SPI, implement timeouts and bus recovery, and prohibit walking during failure</td>
    </tr>
    <tr>
      <td>HAT responsibilities are unclear</td>
      <td>Verify the schematic and keep all application decisions on the ATmega328PB</td>
    </tr>
  </tbody>
</table>
</div>

### 9. Sprint Planning

#### Team Responsibilities

| Team Member | Primary Responsibilities | Planned Deliverables |
|---|---|---|
| Zichao Di | MuJoCo simulation, gait design, coordinated leg motion, and motion-control development | Simulation results, gait parameters, and motion-control demonstrations |
| Lingran Zhang | Mechanical assembly, servo mounting, and physical single-servo testing | Mechanical assembly evidence and servo test documentation |
| Yixuan Ji | Sensor interfaces, bare-metal firmware, and safety integration | Sensor interface code, test records, and integration progress |

#### Expected Development Order

1. Verify one servo and its low-level control interface.
2. Assemble the mechanical structure and achieve a stable standing pose.
3. Tune stationary lateral center-of-mass transfer.
4. Implement and validate one complete step.
5. Extend the gait to at least 10 continuous steps.
6. Integrate VL53L5CX obstacle stopping and validate stable sitting and standing transitions.
7. Add BNO085 attitude protection and communication-fault handling.
8. Perform a final 5-minute integration test with all ten servos active.

#### Sprint Milestones

| Milestone  | Functionality Achieved                                                                                 | Distribution of Work                     |
| ---------- | ------------------------------------------------------------------------------------------------------ | ---------------------------------------- |
| Sprint #1  | Review BOM and power architecture; define ten-servo mechanical layout; begin physical assembly and simulation; attempt initial servo control | BOM and power design status, mechanical photos, and simulation videos; physical single-servo test deferred |
| Sprint #2  | Assemble both legs; complete BNO085 and original light-sensor drivers (historical plan, superseded)                                          | Standing-pose video and sensor logs      |
| MVP Demo   | Implement keyframe gait and reach 10 consecutive steps                                                 | Walking video and step-count log         |
| Final Demo | Integrate ToF obstacle stopping, sitting and standing, fall protection, and final quantitative validation                         | Final demo video and test table          |

#### Definition of Done

The minimum viable project is complete when the robot can:

- Power on, pass self-test, and stand within 5 seconds.
- Walk at least 10 consecutive steps on a level surface.
- Stop safely when the ToF sensor detects an obstacle closer than 0.3 m.
- Remain stopped in double support without falling.
- Complete at least three consecutive sitting-and-standing cycles without falling or external support.
- Stop motion after excessive tilt or a BNO085 communication failure.
- Operate all ten servos without resetting the controller or losing sensor communication.
- Resolve and validate the outstanding course requirements for an analog input and a second output device class (original proposal target; see Final Report for later acceptance status).

#### Optional Advanced Version (Time Permitting)

After the ten-servo baseline has achieved all required objectives, the team may build an advanced fifteen-servo version if sufficient time remains.

- Fifteen-servo body: Extend the mechanical design from ten to fifteen servos for additional joints and more expressive motion.
- Microphone: Trigger actions from clapping, sound intensity, or a keyword.

> Implementation note: Hugging Face hosts openly available models and algorithms for audio interaction. Therefore, the advanced version can focus on adapting an appropriate existing model to the physical robot, including microphone input, embedded deployment, and validation, rather than training a model from scratch.

**This is the end of the Project Proposal section. The remaining sections will be filled out based on the milestone schedule.**

> The Sprint Review sections below record the original plans and results at the time of each review; any references to superseded sensors or functions are historical, not part of the revised design.

## Sprint Review #1 — November 13, 2026

### Last week's progress

**Mechanical design and assembly.** We determined the mounting positions and mechanical structures for all ten servos, with five planned actuated joints per leg. We also began physical assembly of the lower body by installing servos into foot housings and joint brackets and connecting portions of the left and right leg structures. This is a **partial mechanical prototype**, not a completed or powered walking robot. The physical servos have not yet been powered or motion-tested.

**MuJoCo simulation.** We used a virtual duck-robot model in MuJoCo to demonstrate keyboard-controlled **forward, backward, and turning** movements. Two videos document these three motion commands. These results establish virtual motion control only; they do not demonstrate physical walking, gait stability, or embedded servo-control firmware.

**Planning and work completed.** The project BOM has been reviewed, and the power architecture has been determined. Some required components have arrived, but others are still outstanding. The planned single-servo physical control demonstration was **not completed** during Sprint #1; it remains a next-sprint task.

**Proof of work.** The following seven photographs document partial mechanical assembly. The two videos document the confirmed keyboard-controlled MuJoCo motion demonstrations.

#### Mechanical assembly photographs

| Photo | Evidence |
|---|---|
| ![Initial ankle servo assembly](images/sprint1/01_initial_ankle_servo_assembly.jpg) | **Photo 1:** Servos installed in foot bases. |
| ![Left and right leg assembly](images/sprint1/02_left_right_leg_assembly.jpg) | **Photo 2:** Partially assembled left and right legs with joint labels. |
| ![Connected leg frame](images/sprint1/03_connected_leg_frame.jpg) | **Photo 3:** Preliminary connection between leg structures. |
| ![Joint bracket detail](images/sprint1/04_joint_bracket_detail.jpg) | **Photo 4:** Servo and joint-bracket assembly detail. |
| ![Foot servo mounting](images/sprint1/05_foot_servo_mounting.jpg) | **Photo 5:** Servo placement in a foot-related component. |
| ![Internal foot servo wiring](images/sprint1/06_internal_foot_servo_wiring.jpg) | **Photo 6:** Servos and cables positioned inside a foot housing. |
| ![Foot housing fit check](images/sprint1/07_foot_housing_fit_check.jpg) | **Photo 7:** Foot housing positioned around the servo assembly. |

#### Keyboard-controlled simulation videos

- [Simulation video 1 — keyboard control demonstration](videos/sprint1/01_keyboard_control_simulation.mp4)
- [Simulation video 2 — keyboard motion demonstration](videos/sprint1/02_keyboard_motion_simulation.mp4)

### HRS Verification — Sprint #1

**HRS-01 — Ten-servo mechanical layout**

**Requirement:** The mechanical design shall define mounting positions for all ten leg servos, with five actuated joints per leg covering hip, knee, and ankle motion.

**Verification method:** Review the ten-servo leg layout and the assigned joints for each leg. Compare the planned mounting positions with the mechanical design and document the partially assembled structures using the photographs above.

**Result: Verified at the mechanical-design level.** All ten servo mounting positions and corresponding mechanical structures have been determined. The ten-servo leg layout is documented in the Project Proposal, and the photographs show the partial physical implementation. **This verification does not establish that all ten servos are installed, powered, or able to move.**

### SRS Verification — Sprint #1

**SRS-04 — Keyboard-controlled MuJoCo simulation**

**Requirement:** The MuJoCo simulation shall support keyboard-controlled forward, backward, and turning movements of the virtual robot.

**Verification method:** Use keyboard inputs in MuJoCo to command forward, backward, and turning movements, and document the observed virtual robot motion in video recordings.

**Result: Verified at the simulation level.** Forward, backward, and turning movements were demonstrated in MuJoCo. The two linked simulation videos document these movements. **This verification does not establish stable physical walking or operation of the ATmega328PB servo-control firmware.**

### Current state of project

The project is in the **mechanical prototyping and simulation** stage. The ten-servo mechanical layout has been defined, and parts of the leg and foot structures have been assembled. The BOM has been reviewed, and the power architecture has been determined. **Only some of the required components have arrived; others are still outstanding.** The photoresistor has not yet been installed on the physical robot.

MuJoCo keyboard control has demonstrated forward, backward, and turning movements. Physical servos have not yet been powered or motion-tested, and a physical single-servo control demonstration has not been completed. Physical walking, sensor integration, and safe stop/resume have not yet been demonstrated.

**Challenges and next steps:** Complete the mechanical assembly, establish controlled movement of a physical servo, and begin sensor interface testing. The motion-control work must eventually be transferred from the simulation to physical hardware and validated there.

### Next week's plan

For Sprint 2, work is divided into three areas with assigned owners and measurable completion criteria.

| Task | Estimated Time | Assigned Team Member | Definition of Done |
|---|---|---|---|
| **1. Simulation & Motion Control:** Refine MuJoCo forward, backward, and turning control; investigate coordinated joint motion and initial gait parameters for eventual physical implementation. | 8–12 hours | Zichao Di | Document the updated simulation behavior and identify initial gait parameters or motion sequences for subsequent hardware implementation. |
| **2. Mechanical Assembly & Servo Testing:** Continue assembly of legs, feet, and joints; power and command one physical servo; inspect its range of motion. | 6–8 hours | Lingran Zhang | Document the planned assembly progress and demonstrate controlled motion of at least one physical servo, with photos or video. |
| **3. Sensors, Firmware & Safety Integration:** Begin ATmega328PB interfaces for the photoresistor and BNO085 and establish basic firmware structure for future safety logic. | 6–8 hours | Yixuan Ji | Implement and test at least one sensor interface and document its readings or communication results. |

**Sprint 2 verification target:** Document verification of at least one hardware requirement and one software requirement using evidence appropriate to their stated acceptance criteria.


## Sprint Review #2 — November 20, 2026

### Last week's progress

**Mechanical assembly.** During Sprint 2, we completed the remaining mechanical assembly work that was unfinished in Sprint 1. The robot's main body, left and right legs, feet, and joint structures have now been assembled into a complete physical prototype. All ten servos have been installed in their planned mechanical positions, with five servos assigned to each leg. This represents significant progress from the partially assembled lower-body structure documented in Sprint 1.


**Standing Demonstration.** During Sprint 2, we achieved an initial standing configuration of the physical duck robot. The assembled robot can stand upright on both feet, demonstrating that the completed mechanical structure can support a standing posture. However, the robot is not yet fully stable and still requires further adjustments to improve its balance and standing reliability. Improving standing stability will be a priority in the next sprint.


**MuJoCo simulation.** During Sprint 2, we continued developing the MuJoCo simulation, focusing on coordinated leg movements, initial walking gait development, and balance evaluation. The recorded demonstrations show alternating leg movements and an initial walking sequence. One simulation also shows the robot losing balance and falling, highlighting the need for further gait and stability improvements. An additional simulation demonstrates the robot and a moving ball within the MuJoCo environment. These results document our progress in simulated motion development and identify areas for future refinement.


**Project management and coordination.** We met with our project manager to review the current project status and discuss our progress. The meeting provided an opportunity to evaluate the completed mechanical assembly and simulation work and identify priorities for the next sprint.

**Proof of work.** Photographic evidence documents the completed mechanical assembly and initial standing configuration. Three MuJoCo simulation videos document walking gait development, balance behavior, and the robot-and-ball simulation environment.


#### Mechanical assembly and standing photographs

| Photo | Evidence |
|---|---|
| ![Completed duck robot assembly](images/sprint2/01_completed_robot_assembly.JPG) | **Photo 1:** Completed physical assembly of the duck robot, showing the main body, both legs, feet, and installed servos in an upright standing configuration. |


### HRS Verification — Sprint #2

**HRS-01 — Ten-servo mechanical layout**

**Requirement:** The mechanical design shall define mounting positions for all ten leg servos, with five actuated joints per leg covering hip, knee, and ankle motion.

**Verification method:** Inspect the completed mechanical assembly and compare the physical servo mounting positions with the ten-servo leg layout documented in the Project Proposal. Verify that the left and right leg structures contain the planned servo mounting locations and that the servos are installed within the assembled mechanical framework. Document the completed assembly using photographs.

**Result: Verified at the mechanical-assembly level.** All ten servos have been installed in the planned mechanical structure, with five servos assigned to each leg. The previously incomplete leg and foot assemblies have been connected to the robot's main body, forming a complete physical prototype. The Sprint 2 photograph provides visual evidence of the assembled robot. This extends the Sprint 1 verification from mechanical design and partial assembly to completed physical assembly.


**HRS-04 — Standing stability**

**Requirement:** The stopped robot shall remain in double support for 30 seconds without falling.

**Verification method:** Place the fully assembled robot on a level surface with both feet supporting the body. Observe whether the robot can maintain an upright standing configuration. For full HRS-04 verification, conduct a timed 30-second standing test and document whether the robot remains upright throughout the test.

**Result: Partially achieved; further verification required. **During Sprint 2, the physical duck robot was able to stand upright on both feet after completing the mechanical assembly. This demonstrates initial progress toward the standing stability requirement. However, the robot's standing posture is not yet sufficiently stable, and further adjustments are needed to improve its balance. A successful 30-second standing test has not yet been documented.


### SRS Verification — Sprint #2

**SRS-04 — Keyboard-Controlled MuJoCo Simulation**

**Requirement:** The MuJoCo simulation shall support keyboard-controlled forward, backward, and turning movements of the virtual robot.

**Verification Method:** Run the MuJoCo simulation and evaluate the robot's movement behavior using the recorded simulation videos. Review the simulated leg movements, initial walking gait, and balance performance. Compare the Sprint 2 results with the keyboard-controlled movement demonstrations completed during Sprint 1.

**Result: Previously verified in Sprint 1; further simulation development completed in Sprint 2.**

During Sprint 2, we continued improving the MuJoCo simulation and exploring coordinated leg movements and basic walking gait development.

The first simulation video demonstrates alternating leg movements and an initial walking sequence, showing progress toward coordinated motion control.

The second video shows the robot losing balance and falling during simulation. This identifies a stability issue that requires further gait adjustment and improvement.

The third video demonstrates a simulation environment containing the robot and a ball, with visible ball movement. This provides additional evidence of simulation development, although the specific interaction and control mechanism have not yet been verified.

Overall, Sprint 2 achieved further progress in simulated motion development. However, improving walking stability and refining the coordinated leg movements remain important tasks for the next sprint.

**Simulation Evidence:**

- [Video 1: Walking Gait Simulation](videos/sprint2/01_walking_gait_simulation.mp4) — Demonstrates alternating leg movements and initial walking gait development.
- [Video 2: Balance and Fall Simulation](videos/sprint2/02_balance_and_fall_simulation.mp4) — Shows a balance failure during simulation, highlighting the need for improved stability.
- [Video 3: Robot and Ball Simulation](videos/sprint2/03_robot_and_ball_simulation.mp4) — Shows the robot and a moving ball within the MuJoCo simulation environment.

### Next week's plan

For Sprint 3, the proposed focus is to transition from completed mechanical assembly and simulation toward physical motion control, sensor integration, and systematic testing.

| Task | Estimated Time | Assigned Team Member | Definition of Done |
|---|---|---|---|
| **1. Simulation & Gait Development:** Refine the simulated walking gait, adjust joint motion sequences, and prepare initial motion parameters for physical implementation. | 8–12 hours | Zichao Di | Document an updated gait sequence and identify joint parameters that can be used as a starting point for physical servo control. |
| **2. Physical Servo Control & Standing Tests:** Begin controlled testing of the installed servos, inspect joint movement and mechanical limits, and evaluate the robot's standing stability. | 6–8 hours | Lingran Zhang | Demonstrate controlled physical servo movement, document test results, and perform a timed standing test toward HRS-04 verification. |
| **3. Sensor & Firmware Integration:** Continue developing the ATmega328PB interfaces for the photoresistor and BNO085 IMU and begin integrating sensor readings with the robot's safety-control logic. | 6–8 hours | Yixuan Ji | Demonstrate at least one working sensor interface and document the corresponding readings or communication results. |

**Sprint 3 Goal:** Begin connecting the completed physical robot with the control system, validate basic servo movement and standing stability, and continue developing the sensor interfaces required for safe stop/resume functionality.

**Requirement Verification Plan:** Prioritize the remaining standing-stability verification for HRS-04 and continue software requirement verification using documented simulation and firmware tests.


## MVP Demo

> **Historical MVP review:** The following results and remaining tasks reflect the MVP-stage evidence, not the final prototype. Device selections, host identity, and validation status were subsequently updated as described in the Final Report.

At the MVP stage, the assembled YELLOW DUCK prototype demonstrates physical walking, standing, and one sitting-and-standing cycle. The current implementation differs from the original proposal: the available source uses a Linux-based host for motion-policy inference and an AVR microcontroller for low-level control and safety monitoring. The ToF obstacle-stop feature is still pending validation.

### 1. System Block Diagram and Hardware Implementation

The following diagram reflects the interfaces identified in the available source code. Dashed connections indicate planned integration; the exact deployed MCU, Linux board model, power distribution, and sensor wiring must be confirmed against the physical prototype.

```mermaid
flowchart TD
    HOST[Linux host / motion policy] <-->|SPI mode 0, 125 kHz, CRC frames| MCU[ATmega328-series AVR]
    IMU[LSM6DSV IMU] -->|I2C, 100 kHz| MCU
    MCU <-->|USART0, 1 Mbps| BUS[Half-duplex servo interface]
    BUS <--> LEG[10 leg servos]
    BUS <--> HEAD[4 head / neck joints]
    BUS <--> BEAK[Beak servo mapping, ID 34]
    TOF[VL53L5CX ToF - planned] -.->|Host / interface TBD| SYS[Obstacle-stop integration]
    PWR[Power distribution - wiring TBD] -.-> BUS
    PWR -.-> HOST
```

| Component | Implementation / Function | Interface or Status |
|---|---|---|
| Linux host | Motion-policy inference and joint target generation | SPI master; exact Radxa board and deployment configuration not confirmed |
| ATmega328-series MCU | Servo communication, sensor acquisition, feedback and safety checks | SPI slave, I2C, USART; available build defaults to ATmega328P at 16 MHz; ATmega328PB deployment not confirmed |
| LSM6DSV IMU | Accelerometer and gyroscope measurements; gravity-direction estimation | I2C, 100 kHz, configured address `0x6B`; differs from the proposed BNO085 |
| Serial bus servos | Coordinated leg motion and head/neck joint control | Feetech-compatible half-duplex serial protocol, 1 Mbps |
| VL53L5CX ToF | Planned obstacle distance measurement and safe stop below 0.3 m | No ranging driver or integration test identified in the available source snapshot |
| HAT / control-board assembly | Board mounting, interconnection and peripheral wiring | Physical assembly shown below; detailed pinout and power routing pending confirmation |

The available joint mapping includes ten leg joints and four head/neck joints, with a separate beak servo mapping. This establishes the configured joint layout, not independent verification of every installed or actuated joint.

#### Hardware photographs

| Photo | Evidence |
|---|---|
| <img src="images/mvp/01_robot_overall.jpg" alt="Assembled YELLOW DUCK prototype" width="280"> | **Figure 1.** Assembled robot with head, body, actuated legs, and an upright standing configuration. |
| <img src="images/mvp/02_control_board.jpg" alt="Internal control board assembly" width="280"> | **Figure 2.** Internal stacked control boards, connected cables, and powered board indicators. The onboard indicators are not the retired application-level LED status feature. |
| <img src="images/mvp/03_leg_wiring.jpg" alt="Leg servo installation and wiring" width="280"> | **Figure 3.** Leg assembly and servo harness connections. |
| <img src="images/mvp/04_head_wiring.jpg" alt="Head servo assembly and internal cable routing" width="280"> | **Figure 4.** Internal head assembly showing servo mounting, 3D-printed support structure, and cable routing. |

### 2. Firmware Implementation

#### 2.1 Embedded firmware

The available register-level C implementation in `code/main.c` targets an approximately 20 ms control-loop period. It polls servo feedback, reads the IMU, publishes SPI feedback, and issues joint position commands when motion-enable and safety conditions are satisfied.

#### 2.2 Critical interfaces and drivers

| Module / Interface | Implementation |
|---|---|
| SPI | The Linux `walk_host.py` program uses `spidev` in mode 0 at 125 kHz. The AVR operates as the slave. The protocol exchanges 90-byte frames with CRC verification. |
| Servo bus | AVR USART0 communicates at 1 Mbps through an external half-duplex adapter; PD2 controls the transmit/receive direction. |
| IMU | The available LSM6DSV interface reads acceleration and angular velocity via 100 kHz I2C. Body-frame calibration and gravity-direction estimation provide attitude feedback. |
| Safety logic | Motion commands are gated by motion enable, joint calibration, valid feedback, servo voltage, and inclination conditions. The nominal inclination boundary in the available source is approximately 20 degrees. |

#### 2.3 Host-side application logic

The host-side velocity-policy program consumes robot feedback and generates joint position targets. It includes joint target limiting, gradual motion transitions, and recovery toward a home pose. The source snapshot also contains velocity-model files and a sit–stand checkpoint. A complete sit–stand execution entry point and all dependencies needed to reproduce the host deployment were not available in the reviewed snapshot.

The supplied Makefile defaults to `ENABLE_MOTION=0`, the included HEX files are described as read-only diagnostic firmware, and the provided calibration entries are marked unverified. Consequently, the supplied code establishes the design and available implementation, but not the exact firmware binary, host configuration or model used in the recorded physical demonstrations.

### 3. Device Demonstration

The team recorded three physical demonstrations. Walking and standing results are based on the team's confirmed acceptance-test observations; the video durations are measured from the submitted media files. The demonstration recordings are not matched to the historical telemetry logs or a specific deployment build.

| Demonstration | Evidence | Observed / Team-reported Result |
|---|---|---|
| Continuous walking | [Walking video](https://github.com/upenn-embedded/ese5190f26-finalproject-t29/blob/main/videos/mvp/01_walking.mp4) (13.37 s) | At least 10 consecutive steps, as confirmed by the team; no external distance measurement was provided. |
| Standing stability | [Standing video](https://github.com/upenn-embedded/ese5190f26-finalproject-t29/blob/main/videos/mvp/02_standing.mp4) (30.77 s) | At least 30 seconds of stable standing without falling, as confirmed by the team. |
| Sitting and standing | [Sit–stand video](https://github.com/upenn-embedded/ese5190f26-finalproject-t29/blob/main/videos/mvp/03_sit_stand.mp4) (10.07 s) | One complete sitting-and-standing cycle; three consecutive cycles have not yet been demonstrated. |

#### Historical experimental logs

The reviewed data inventory contains 37 recorded trials: 18 completed walking trials, 11 trials grouped as falls or inclination-protection events, four early-stop trials, and four standing tests. These categories include different experimental conditions and should not be interpreted as a controlled walking success-rate measurement.

A representative completed walking trial, `walk-flat-lean4-s09-v015-10s-1786582304` (log label `walk-1104`), recorded 563 frames over 11.50 s, with a maximum inclination of 9.20 degrees and a minimum reported servo voltage of 7.4 V. This is a historical telemetry result, not a measurement from the linked walking video. Distance traveled and the exact deployed model have not been established for that trial.

### 4. SRS Validation

The requirement descriptions and IDs below are retained from the MVP review. At that stage, SRS-02 specified BNO085 and SRS-05 specified ToF obstacle stopping; the current SRS instead specifies LSM6DSV in SRS-02, BH1750 in SRS-05, and LED timing in SRS-06. The following historical outcomes are not final acceptance results.

| ID | Requirement | Verification Method / Result | Status |
|---|---|---|---|
| SRS-01 | Complete self-test and reach standing within 5 s after power-on | Standing has been demonstrated, but a timed power-on/self-test sequence has not been documented. | Not Verified |
| SRS-02 | Acquire BNO085 attitude data at no less than 25 Hz | Historical attitude logs update at 48.88–50.00 Hz in the representative trials below. Hardware sample frequency and deployed IMU identity remain unverified. | Partially Verified |
| SRS-03 | Stop gait generation within 200 ms of exceeding the fall threshold | Historical logs record tilt-protection exits near the nominal 20-degree boundary; protection-to-gait-stop latency cannot be determined. | Partially Verified |
| SRS-04 | Keyboard-controlled forward, backward and turning motion in MuJoCo | Previously verified at the simulation level in Sprint #1; reuse the two [keyboard-control](videos/sprint1/01_keyboard_control_simulation.mp4) and [keyboard-motion](videos/sprint1/02_keyboard_motion_simulation.mp4) videos. | Passed (Simulation) |
| SRS-05 | Initiate safe stopping when a valid ToF range is below 0.3 m | No obstacle-range/control-response trace is available. | Not Verified |

#### SRS-02 — Attitude logging frequency

The logging rate was calculated from timestamped JSON and CSV records as `f = (N - 1) / (t_last - t_first)`. Inclination relative to upright was derived from the logged gravity vector using `atan2(sqrt(gx^2 + gy^2), -gz)`.

| Historical log (JSON / CSV basename) | Frames | Logging Rate | Maximum Inclination |
|---|---:|---:|---:|
| `walk-150hz-1795644431` | 322 | 49.54 Hz | 8.68° |
| `walk-flat-lean4-s09-v015-10s-1786582304` | 563 | 48.88 Hz | 9.20° |
| `stand-lean4-1786581061` | 1,500 | 50.00 Hz | 10.65° |
| `stand-release-1786580814` | 1,500 | 50.00 Hz | 104.83° |

The observed log-update rates exceed 25 Hz. They do not establish the IMU chip's actual sampling frequency or absolute roll/pitch accuracy. The final trial records a large inclination during a release test; it is not evidence of stable standing.

#### SRS-03 — Inclination protection

The available `code/main.c` and `code/walk_host.py` use a nominal gravity-vector boundary of `-0.9396926`, approximately `-cos(20 degrees)`. Representative trials recorded the following final observations:

| Historical log (JSON / CSV basename) | Previous Inclination | First Observed Inclination Above 20° | Interval |
|---|---|---|---:|
| `walk-legacy-s07-v015-10s-1786577686` | 18.14° at 2.5433 s | 20.04° at 2.5636 s | 20.3 ms |
| `sm-v10-680-1126-031726` | 19.54° at 2.7441 s | 20.85° at 2.7641 s | 20.0 ms |
| `sm-v10-680-stand-imu-1126-034131` | 18.08° at 1.1143 s | 20.07° at 1.1343 s | 20.0 ms |

All three records include the reason `Walking tilt protection triggered`. The intervals above are between adjacent logged observations, **not measured stopping-response times**. Other records include a protection exit below 20 degrees and a release test that continued logging after exceeding the nominal threshold. The deployed thresholds and the 200 ms gait-stop requirement therefore remain unverified.

The underlying telemetry values and file names are taken from the team's source/log review. The raw JSON/CSV files are not bundled with these README assets; they should be retained in the project repository for reproducible verification.

### 5. HRS Validation

The historical MVP HRS-05 evaluated the planned VL53L5CX ToF sensor. The current HRS-05 evaluates the Sharp analog distance sensor; HRS-06 and HRS-07 were added later. The table below retains the original MVP outcomes.

| ID | Requirement | Verification Method / Result | Status |
|---|---|---|---|
| HRS-01 | Define mounting locations for ten leg servos, five per leg | Review mechanical layout and the assembled robot photographs; previously verified in Sprint #2. | Passed |
| HRS-02 | All ten servos move without MCU reset or sustained sensor communication loss | Short motion trials are available. The required reliability behavior has not been independently established, and the planned 5-minute integrated test is outstanding. | Not Verified |
| HRS-03 | At least 10 consecutive steps on a level surface | Team confirms at least 10 consecutive steps; [walking video](https://github.com/upenn-embedded/ese5190f26-finalproject-t29/blob/main/videos/mvp/01_walking.mp4) documents the demonstration. | Passed (Team-reported) |
| HRS-04 | Remain in double support for 30 s without falling | Team confirms stable standing for at least 30 s; [standing video](https://github.com/upenn-embedded/ese5190f26-finalproject-t29/blob/main/videos/mvp/02_standing.mp4) has a duration of 30.77 s. | Passed (Team-reported) |
| HRS-05 | Valid ToF ranges at 0.20, 0.40 and 0.60 m, with absolute error no greater than 0.05 m | No reference-distance measurements or ToF ranging logs have been provided. | Not Verified |

**Additional motion test — Sitting and standing:** The team demonstrated one complete cycle (standing, sitting, and returning to standing). The final target is at least three consecutive cycles without falling or external support. **Partially Achieved** (1 of 3 cycles demonstrated). The linked demonstration does not independently quantify external support or joint trajectories.

### 6. Remaining Elements and Integration

The mechanical assembly, physical standing and walking demonstrations, and an initial sitting-and-standing cycle are the main MVP accomplishments. The remaining tasks are:

- Integrate and test the VL53L5CX ToF module and demonstrate obstacle-triggered stopping below 0.3 m without collision.
- Improve gait repeatability and complete at least three consecutive sitting-and-standing cycles.
- Measure startup duration, IMU hardware sampling frequency, and inclination-protection response time.
- Complete the five-minute multi-servo power and communication stability test.
- Record the actual MCU, host board, IMU, wiring, build options, and deployed model versions; reconcile these with the proposal and demonstration logs.
- Resolve the course requirements for an analog input and a second output-device class after retiring the photoresistor and application-level status LEDs. Confirm any design exceptions with the teaching team.

### 7. Remaining Risks and Mitigation

The highest remaining integration risk is achieving repeatable, stable physical motion while introducing obstacle-triggered stopping. Historical logs show inclination-protection exits and low-voltage stops, so safe integration must be verified rather than inferred from short successful demonstrations.

| Risk | Mitigation |
|---|---|
| Loss of balance during walking or sit–stand transitions | Refine calibration and motion transitions; repeat supervised tests and record failures as well as successes. |
| Delayed or invalid obstacle ranging | Compare ToF readings against measured references, test the 0.3 m boundary, and record the stop command and physical response. |
| Voltage drops or communication loss during multi-servo motion | Monitor servo voltage, MCU reset events and communication errors during a five-minute test. |
| Unverified deployment configuration | Record the firmware build, calibration, host launch options and model version alongside new test logs. |
| Course requirements not satisfied by revised hardware | Review the analog-input and second-output-device requirements with the Account Manager and document the agreed resolution. |

### 8. Questions for the Teaching Team

1. What measurement setup is recommended to validate inclination-protection latency and gait-command shutdown within 200 ms?
2. Is the current host/AVR division of motion-control responsibilities acceptable, given the revised design and bare-metal firmware requirement?
3. What alternatives or approved design changes are acceptable for the analog-input and second-output-device requirements after removing the photoresistor and application-level LEDs?
4. What additional evidence would the teaching team recommend for the ToF stopping and multi-servo power-integrity tests?

## Final Report

The final Yellow Duck Robot can stand, walk, sit down, stand up again, and pick up objects. We also developed MicroDuck Control, a browser-based interface for motion control, real-time 3D pose synchronization, and sensor data visualization. The following sections follow the final project grading rubric.

### Final Product Demonstration

The following video demonstrates the robot's standing,
walking, sitting, standing-up, and object pickup motions.

<video width="420" controls playsinline preload="metadata">
  <source src="videos/final_demo.mp4" type="video/mp4">
</video>

[Watch the Final Demonstration Video](https://upenn-embedded.github.io/ese5190f26-finalproject-t29/videos/final_demo.mp4)


### 1. Topics 

- **Interrupts:** Interrupt-driven firmware is part of the low-level control design for time-sensitive tasks on the ATmega328. The final interrupt configuration and response timing have not been separately documented.
- **Noise Filtering and Signal Conditioning:** Sensor processing supports attitude estimation and reliable distance measurements. The specific final filtering implementation and its quantitative performance have not been separately documented.
- **AI Model Deployment:** The Radxa 3E runs the AI motion policy and generates joint position targets because the ATmega328 cannot execute the model at the required speed.

### 2. Output Device 

The implemented output-device class is the serial bus servo system. Ten leg servos (five per leg) provide coordinated standing, walking, sitting, and standing-up movements. The robot also performs object pickup. The second specified output is an LED intended to illuminate for two seconds after HOME. The latest evidence reports that it is not yet fitted or driven; SRS-06 and HRS-07 are not met.

### 3. Input Device

The LSM6DSV IMU measures acceleration and angular velocity for attitude estimation and balance monitoring. The BH1750 measures ambient light intensity and detects covering of the sensor. The latest logs identify the VL53L5CX digital ToF sensor as the obstacle-distance input; the Sharp infrared analog-input response has been evaluated through an offline model, and the team reports passing subsequent analog hardware acceptance. The website visualizes IMU, light, and ToF data in dedicated panels.

### 4. Analog Sensing

The Sharp GP2Y0A21YK0F infrared distance sensor provides a nonlinear analog voltage response over a distance range of 0.10–0.80 m. The analog interface design uses a regulated 5 V supply, a common ground, and a 10-bit ADC on the ATmega328. The conversion is given by `ADC = round(1023 × Vout / 5)`, assuming a 5 V reference. Distance is estimated by interpolation in reciprocal distance using the [sensor characteristic curve](https://global.sharp/products/device/lineup/data/pdf/datasheet/gp2y0a21yk_e.pdf).

**Calibration reference:**

| Distance (m) | Output voltage (V) | ADC code |
|---:|---:|---:|
| 0.20 | 1.300 | 266 |
| 0.40 | 0.740 | 151 |
| 0.60 | 0.510 | 104 |

**Distance and analog response:**

| Time (s) | Distance (m) | Output voltage (V) | ADC code |
|---:|---:|---:|---:|
| 0.0 | 0.453 | 0.664 | 136 |
| 0.2 | 0.249 | 1.084 | 222 |
| 0.4 | 0.430 | 0.695 | 142 |
| 0.6 | 0.426 | 0.700 | 143 |
| 1.0 | 0.390 | 0.755 | 154 |
| 2.2 | 0.197 | 1.316 | 269 |
| 3.5 | 0.132 | 1.833 | 375 |
| 4.5 | 0.268 | 1.020 | 209 |
| 5.0 | 0.197 | 1.316 | 269 |
| 7.6 | 0.053 | — | — |


![Sharp voltage and ADC response](2/HRS-05_analog_model/sharp_model_trace.png)


**Model validation: Complete.** All 44 in-range ADC codes and all three nominal calibration codes agree with the ideal conversion formula; all 33 below-range samples were excluded. **Subsequent hardware acceptance: Passed (team-reported).** The team reports completing the Sharp analog-input hardware acceptance after this model evaluation. Separate raw hardware readings are not included in the supplied archive.

**Data:** [Distance and analog response CSV](2/HRS-05_analog_model/sharp_model_estimates.csv) · [Calibration reference CSV](2/HRS-05_analog_model/sharp_calibration_reference.csv) · [HRS-05 validation](#hrs-05--analog-infrared-distance-sensing).

### 5. Serial Communication

The system uses three serial communication interfaces:

- **I2C:** Communication with the LSM6DSV IMU and BH1750 light sensor.
- **SPI:** Bidirectional exchange of joint targets and robot feedback between the Radxa 3E and ATmega328.
- **USART:** Half-duplex serial communication with the servos through the HAT / servo interface.

### 6. Complexity

The project extends beyond the Lab 3 Theremin by coordinating ten leg joints for bipedal movement, deploying an AI motion model on a separate Linux host, integrating multiple sensors and communication interfaces, and supporting object pickup. It also includes MuJoCo simulation and a browser-based digital twin for robot control and monitoring. Achieving stable physical motion requires coordination between the mechanical structure, power system, embedded firmware, and AI motion policy.

### 7. Integration 

The Radxa 3E performs AI model inference and generates joint targets, while the ATmega328 handles sensor acquisition, low-level servo communication, and safety monitoring. Robot feedback is exchanged through SPI. MicroDuck Control provides a unified interface for commanding the robot and monitoring its state.

#### MicroDuck Control Website

**Local dashboard:** [http://127.0.0.1:8080/](http://127.0.0.1:8080/)

The website combines robot control, real-time 3D pose visualization, sensor data visualization, and system diagnostics in one interface.

| Module | Function |
|---|---|
| Digital Twin | Displays the robot's 3D pose using joint feedback and IMU orientation in Live mode. When the physical robot's head is manually raised, the virtual robot reflects the movement in real time. Users can rotate the view or select front and side views. |
| Motion Control | Provides controls for forward and backward walking, turning, stopping, returning home, sitting, standing up, object pickup, and emergency stop. It also supports keyboard shortcuts and motion settings. Backward walking and turning have not yet been verified on the physical robot. |
| ToF Data Visualization | Displays obstacle distance, obstacle zones, update rate, and a color-coded 8 × 8 distance heatmap. The screenshot shows Demo mode, so it alone does not establish live ranging. The latest walking log 0045 provides separate evidence of live ToF range variation, but no calibrated accuracy test or obstacle-stop test. |
| IMU Data Visualization | Displays roll, pitch, total tilt, acceleration, angular velocity, and gravity direction, with time-series plots for monitoring motion and balance. |
| BH1750 Light Data Visualization | Displays light intensity in lux, ambient baseline, cover threshold, and cover duration, with a light intensity plot. The interface supports a two-second cover-to-home command. |
| Connection and Status | Provides WebSocket connection controls and displays servo voltage, joint feedback, telemetry, and control-loop status. |

Demo mode uses synthetic data without sending servo commands, while Live mode is used for robot communication. The dashboard displays 14 joint feedback channels, including the ten leg joints specified in HRS-01; the latest HOME logs additionally report torque checks on 15 servos, including the separately mapped mouth servo. The dashboard screenshot below shows the interface in Demo mode. This local control website is separate from the public GitHub Pages project report.

![MicroDuck Control Website — dashboard in Demo mode](images/final/microduck_dashboard.png)

### SRS and HRS Validation Summary

The following final validation uses the team’s evidence package dated December 5, 2026, which documents real-robot controller logs from the December 3–4 testing sessions and a new headless MuJoCo simulation. The 13 requirement definitions in Sections 5 and 6 are unchanged. Eight requirements are met (including HRS-03 with measurement caveats), one is partially met, and four are not met or not implemented. The figures, extracted CSV data, simulation trace and test descriptions are provided in the [requirement evidence folder](2/README.md); the [machine-readable summary](2/results.json) is also included. Original full board action logs and `events.log` were not included in the supplied archive; the conclusions below use the team's extracted records and documented implementation behavior, not an independent replay of the physical tests.

| Requirement group | Met | Partial | Not met / not implemented |
|---|---:|---:|---:|
| SRS (6) | 4 | 1 | 1 |
| HRS (7) | 4 | 0 | 3 |
| **Total (13)** | **8** | **1** | **4** |

#### 3.1 Software Requirements Specification (SRS) Results

| ID | Acceptance criterion | Final verification result | Status |
|---|---|---|---|
| SRS-01 | Self-test and standing within 5 s of power-on | 45 HOME runs: 4.27–4.32 s from command to verified standing; board boot and manual controller start are excluded. | Partial |
| SRS-02 | LSM6DSV acquisition and attitude update ≥ 25 Hz | 86 action logs, minimum 48.51 Hz, mean 49.49 Hz; nominal loop 50 Hz. | Met |
| SRS-03 | Inclination > 20°: stop gait generation within 200 ms | Three real walking aborts; the documented controller aborts gait in the threshold-crossing control tick (nominally ≤ 20 ms). | Met (control-loop evidence) |
| SRS-04 | Keyboard-driven forward, backward and turning motion in MuJoCo | New headless test with W/X/A/D/Space; all directions responded, no fall. | Met |
| SRS-05 | BH1750 light acquisition over I2C | Bus 5, address 0x23, nominal 10 Hz; 67 runs contain lux readings. | Met |
| SRS-06 | LED illuminates for 2 s after return to initial state | HOME completion event exists, but LED hardware and drive are not implemented. | Not implemented |

##### SRS-01 — Startup self-test and HOME timing

**Method:** Review startup self-test records and measure time from each HOME command to the verified standing pose. HOME checks joint position error and torque; four startup self-tests are reported in the source evidence.

**Result:** All 45 HOME transitions took 4.27–4.32 s, with joint error 0.28–2.59° and the torque check covering all 15 servos. This does not satisfy the full power-on criterion: Linux boot and manual startup take longer than 5 s. **Partial.**

![SRS-01 HOME duration and joint error distributions](2/SRS-01_startup_home/home_time.png)

*Figure 5. HOME command-to-standing time and final joint error for 45 real-robot trials.*

Evidence: [test description](2/SRS-01_startup_home/README.md) · [HOME timing CSV](2/SRS-01_startup_home/home_runs.csv).

##### SRS-02 — IMU acquisition and attitude update rate

**Method:** Compute the update frequency per action log using the recorded timestamps; examine successive tick intervals and changes in gyroscope readings. The evidence describes LSM6DSV acquisition and gravity estimation on each nominal 50 Hz control tick.

| Metric | Result |
|---|---:|
| Action logs analyzed | 86 |
| Minimum / mean update rate | 48.51 / 49.49 Hz |
| Median sample interval | 19.97 ms |
| Intervals ≤ 40 ms | 99.61% of 22,728 |
| Longest observed gap | 106 ms |
| Ticks with changed gyro data | 100% |

**Result: Met.** All run-average update rates exceed 25 Hz. Occasional late ticks remain; the result establishes the controller's acquisition/update rate, not independently measured internal IMU output-data-rate timing.

![SRS-02 IMU sample intervals and per-run rates](2/SRS-02_IMU_rate/imu_rate.png)

*Figure 6. Logged sample-interval distribution and update rate across 86 real action logs.*

Evidence: [test description](2/SRS-02_IMU_rate/README.md) · [per-log CSV](2/SRS-02_IMU_rate/imu_rate_per_log.csv).

##### SRS-03 — Inclination-triggered gait protection

**Method:** Review the documented 50 Hz controller logic and three real walking aborts. When estimated inclination exceeds 20°, the documented `Walk.step` → `Abort` → `abort()` path stops gait generation in that control tick. The final aborting tick is not stored as a regular row; its inclination comes from the abort reason.

| Trial | Last logged inclination | Inclination at abort | Nominal crossing-to-gait-stop bound |
|---|---:|---:|---:|
| 0054-walk | 19.3° | 23.1° | ≤ 20 ms |
| 0059-walk | 19.4° | 21.6° | ≤ 20 ms |
| 0086-walk | 19.6° | 22.5° | ≤ 20 ms |

**Result: Met based on control-loop evidence.** The documented same-tick gait abort is within the 200 ms requirement under nominal timing. The bound is derived from the controller period and abort behavior, not a separately instrumented latency measurement; it does not establish the time for mechanical joints to become stationary.

![SRS-03 inclination traces and gait abort points](2/SRS-03_tilt_stop/tilt_stop_cases.png)

*Figure 7. Three real walking tests with inclination exceeding the 20° limit and a recorded protection abort.*

Evidence: [test description](2/SRS-03_tilt_stop/README.md) · [abort cases CSV](2/SRS-03_tilt_stop/tilt_stop_cases.csv).

##### SRS-04 — MuJoCo keyboard control

**Method:** Run the supplied headless simulation test using the same key codes as the interactive controller: W×6, Space, X×6, Space, A×5, Space, D×5, Space. Record base velocity and trajectory.

| Command | Requested linear / angular velocity | Measured linear / angular velocity |
|---|---|---|
| Forward (W) | 0.15 m/s / 0 rad/s | 0.084 m/s / 0.032 rad/s |
| Backward (X) | −0.15 m/s / 0 rad/s | −0.060 m/s / 0.043 rad/s |
| Left (A) | 0 m/s / 0.5 rad/s | 0.002 m/s / 0.307 rad/s |
| Right (D) | 0 m/s / −0.5 rad/s | −0.001 m/s / −0.198 rad/s |

**Result: Met (simulation).** Forward travel was approximately 0.37 m, backward travel approximately 0.25 m; both turn commands produced the expected angular-velocity signs. The minimum base height was 0.115 m, no fall was recorded, and the final state was `standing`. This is not a physical backward-walking or turning test.

![SRS-04 simulated keyboard-driven trajectory and velocity response](2/SRS-04_MuJoCo_keyboard/srs04_keyboard_drive.png)

*Figure 8. MuJoCo base trajectory and commanded versus measured velocities.*

Evidence: [test description](2/SRS-04_MuJoCo_keyboard/README.md) · [key presses](2/SRS-04_MuJoCo_keyboard/key_presses.csv) · [summary JSON](2/SRS-04_MuJoCo_keyboard/srs04_summary.json) · [full simulation trace](2/SRS-04_MuJoCo_keyboard/srs04_run.json) · [test script](2/SRS-04_MuJoCo_keyboard/srs04_keyboard_test.py).

##### SRS-05 — BH1750 light acquisition through I2C

**Method:** Review the documented daemon configuration and the logged lux values. The BH1750 is read through `/dev/i2c-5` (address `0x23`) in continuous high-resolution mode every fifth nominal 50 Hz control tick.

**Result: Met.** The configured acquisition rate is 10 Hz; 67 real action logs contain BH1750 readings from 1.7 to 449.2 lx. The sensor data is also streamed to the web dashboard. The rate is a configured polling rate rather than a separate bus-timing measurement.

![SRS-05 BH1750 example trace and per-run lux range](2/SRS-05_BH1750_I2C/bh1750_readings.png)

*Figure 9. Example light-intensity trace and measured lux ranges across the recorded runs.*

Evidence: [test description](2/SRS-05_BH1750_I2C/README.md) · [per-log lux CSV](2/SRS-05_BH1750_I2C/bh1750_per_log.csv).

##### SRS-06 — Two-second LED indication

**Result: Not implemented.** The controller already produces a HOME completion event, but no application LED is fitted or driven. A future implementation must connect the output, trigger it on HOME completion, and measure the two-second on-time. Existing onboard board indicators do not demonstrate this requirement.

#### 3.2 Hardware Requirements Specification (HRS) Results

| ID | Acceptance criterion | Final verification result | Status |
|---|---|---|---|
| HRS-01 | Ten leg servos, five joints per leg | Ten HD-1910 leg servos mapped to IDs 10–14 and 20–24. | Met |
| HRS-02 | All ten servos move without MCU reset or sustained communication loss | Servo bus dropouts and three board power-loss/reboot events reported; minimum reported servo voltage 7.4 V. | Not met |
| HRS-03 | ≥ 10 consecutive steps on level ground with all ten leg servos | Ten normally ended walks with ≥ 10 estimated alternating steps; best approximately 42 in 8.5 s. | Met, with caveats |
| HRS-04 | Standing in double support for ≥ 30 s without falling | Three qualifying HOME holds: 454.0, 131.4 and 36.1 s, upright at the following action. Prior 30.77 s video retained. | Met |
| HRS-05 | Sharp GP2Y0A21YK0F ADC ranging error ≤ 0.05 m at 0.20, 0.40 and 0.60 m | ToF-based model evaluation complete; subsequent Sharp hardware acceptance passed, as reported by the team. Separate measured errors are not supplied. | Passed (team-reported) |
| HRS-06 | BH1750 through I2C reads lower when covered | All 69 covered observations below baseline; median ratio 0.27, maximum 0.49. | Met |
| HRS-07 | LED electrically connected and visibly indicates initial state | No application LED fitted. | Not implemented |

##### HRS-01 — Ten-servo leg layout

**Method:** Inspect the joint mapping in the latest evidence and compare it with the assembled prototype and the simulation model. The actual map uses hip yaw, hip roll, hip pitch, knee and ankle joints on each side, rather than the original proposal's joint naming.

| Joint | Left servo ID | Right servo ID |
|---|---:|---:|
| Hip yaw | 20 | 10 |
| Hip roll | 21 | 11 |
| Hip pitch | 22 | 12 |
| Knee | 23 | 13 |
| Ankle | 24 | 14 |

**Result: Met.** Ten HD-1910 leg servos are accounted for. Head/neck joints (IDs 30–33) and the mouth servo (ID 34) are separate from the leg count. The earlier assembly photographs remain supporting evidence.

Evidence: [test description](2/HRS-01_leg_servos/README.md) · [joint mapping CSV](2/HRS-01_leg_servos/joint_table.csv).

##### HRS-02 — Power integrity and communication reliability

**Result: Not met.** The team's evidence summary reports nine servo dropouts in walk 0033 and fourteen in sit/stand 0062, with other dropouts concentrated around IDs 10–14 and 34. Three board power-loss/reboot events occurred; reported minimum voltage was 7.4 V. A weak battery and a loose shared bus cable/connector are suspected contributors, not proven root causes. The full original event log is not included in the archive. Inspect power distribution and bus connectors, then repeat the simultaneous-motion and five-minute integration tests while recording voltage and communication errors.

Evidence: [failure notes in the evidence summary](2/README.md#notes-for-the-report).

##### HRS-03 — Continuous walking

**Method:** Analyze alternating knee feedback from real walks. The supplied procedure removes a 0.5 s moving average and counts upward zero crossings on both legs; one gait cycle corresponds to two estimated steps. Only normally ended walks are counted as qualifying trials.

**Result: Met, with caveats.** Ten normally ended walks had at least ten estimated steps. The best trial, `0022-walk`, recorded 21 gait cycles (approximately 42 steps) in 8.5 s, 4.94 steps/s, left/right knee excursions of 21.2°/24.8° peak-to-peak and maximum inclination of 13.1°. Three tilt-protection aborts and three servo-dropout stops were excluded. The legacy gait has short, shuffling steps; step counts are estimates from joint motion rather than external foot-contact measurements.

![HRS-03 best walking trial joint feedback and tilt](2/HRS-03_steps/steps_0022-walk.png)

*Figure 10. Knee and hip-pitch feedback, tilt and commanded speed for trial 0022-walk.*

A separate run, `0045-walk`, recorded a ToF distance decrease from approximately 0.43 m to 0.05 m in 7.6 s toward a static obstacle. This suggests approximately 0.4 m of forward progress but does not replace an external travel-distance measurement or establish calibrated ToF accuracy or successful obstacle stopping.

![HRS-03 ToF range variation during trial 0045](2/HRS-03_steps/forward_travel_tof_0045.png)

*Figure 11. Indirect evidence of forward travel from decreasing ToF range.*

Evidence: [test description](2/HRS-03_steps/README.md) · [walking trials CSV](2/HRS-03_steps/steps_per_walk.csv) · [prior walking video](https://github.com/upenn-embedded/ese5190f26-finalproject-t29/blob/main/videos/mvp/01_walking.mp4).

##### HRS-04 — Standing stability

**Method:** Measure elapsed time from successful HOME completion to the next action. A qualifying hold must last at least 30 s and end with inclination below 15°.

| Hold duration | Next action | Inclination at end |
|---:|---|---:|
| 454.0 s | Walk | 2.4° |
| 131.4 s | HOME | 6.99° |
| 36.1 s | Walk | 6.73° |

**Result: Met with supporting evidence.** Three holds exceeded 30 s and ended upright. The longest was 454 s. Inclination during the holds was not logged continuously, so these durations are inferred from events rather than continuous attitude traces. The earlier 30.77 s standing video provides additional direct demonstration of the 30 s target.

![HRS-04 standing hold durations with upright qualifying holds highlighted](2/HRS-04_standing_30s/stand_holds.png)

*Figure 12. Standing hold durations following HOME; green bars denote the qualifying upright holds.*

Evidence: [test description](2/HRS-04_standing_30s/README.md) · [hold durations CSV](2/HRS-04_standing_30s/stand_holds.csv) · [prior standing video](https://github.com/upenn-embedded/ese5190f26-finalproject-t29/blob/main/videos/mvp/02_standing.mp4).

##### HRS-05 — Analog infrared distance sensing

**Method:** Evaluate the analog response for the `0045-walk` distance trace at 0.1 s intervals using the sensor characteristic and ADC conversion in Section 4. Exclude distances below 0.10 m.

| Reference distance (m) | Nominal modeled output (V) | Expected ADC code |
|---:|---:|---:|
| 0.20 | 1.300 | 266 |
| 0.40 | 0.740 | 151 |
| 0.60 | 0.510 | 104 |

| Replay metric | Result |
|---|---:|
| Approximate trace samples | 77 |
| In-range model predictions | 44 |
| Below-range samples excluded | 33 |
| Modeled voltage range | 0.664–2.243 V |
| Modeled ADC code range | 136–459 |

![Sharp analog response data](2/HRS-05_analog_model/sharp_model_trace.png)

*Figure 11a. Sharp analog response and ADC codes for the walking trial; gaps indicate out-of-range distances.*


**Result: Model validation complete.** All 44 valid replay codes and three nominal calibration codes agree with the ideal ADC conversion; all 33 below-range samples were correctly excluded. **Subsequent HRS-05 hardware acceptance: Passed (team-reported).** The team reports passing the later hardware acceptance; independent reference-distance errors and raw ADC readings from that test are not included in this archive.

Evidence: [equivalent input method](2/HRS-05_analog_model/README.md) · [replay CSV](2/HRS-05_analog_model/sharp_model_estimates.csv) · [calibration reference CSV](2/HRS-05_analog_model/sharp_calibration_reference.csv) · [original ToF test](2/HRS-03_steps/README.md).

##### HRS-06 — BH1750 covered versus uncovered measurements

**Method:** Compare each recorded covered or cover-trigger observation with the running uncovered-light baseline. The controller defines coverage below 0.4 × baseline and triggers HOME after 2 s of continuous coverage; release uses a 0.6 × baseline threshold.

| Measure | Result |
|---|---:|
| Cover detections | 45 |
| Cover-to-HOME triggers | 24 |
| Covered / cover-trigger observations | 69 |
| Median / maximum covered-to-baseline ratio | 0.27 / 0.49 |
| Release events | 37 |

**Result: Met.** All 69 covered/cover-trigger observations were lower than the uncovered baseline. The median ratio of 0.27 represents a typical relative light reduction of approximately 73%. These 69 observations comprise cover detections and HOME-trigger records, not 69 independent controlled trials.

![HRS-06 covered versus uncovered light readings and ratio distribution](2/HRS-06_BH1750_cover/cover_vs_uncovered.png)

*Figure 13. Paired BH1750 covered and ambient-baseline readings, and their ratio distribution.*

Evidence: [test description](2/HRS-06_BH1750_cover/README.md) · [cover events CSV](2/HRS-06_BH1750_cover/cover_events.csv).

##### HRS-07 — LED hardware indication

**Result: Not implemented.** There is no application-controlled LED connected in the latest test configuration. Electrical connection, visible indication and the SRS-06 timing must still be demonstrated.

#### Evidence limitations and remaining work

The board has no real-time clock; the source evidence reports incorrect wall-clock timestamps, so trial identifiers are used to establish sequence. Six logs (0035–0038, 0092 and 0093) were lost in power cuts. The team reports adding `fsync` and rename-based log writing to reduce that risk. Raw board logs and the per-run sensor plots from the separately mentioned folder `1` were not supplied in the evidence package. The included extracted CSVs and simulation JSON support inspection of the reported results, but complete independent reproduction requires the original controller logs and runtime dependencies. The previous [MVP SRS Validation](#4-srs-validation) and [MVP HRS Validation](#5-hrs-validation) remain historical records. The analog-input model evaluation is complete and the team reports passing subsequent Sharp hardware acceptance. Separate raw ADC records and measured reference-distance errors from that acceptance are not supplied. The final evidence does not establish the second-output-device course requirement or full validation of the original obstacle-stop and three-consecutive-sit–stand targets.

### Conclusion

Our final project successfully combines bipedal locomotion,
object pickup, embedded control, AI model deployment, and
a browser-based monitoring interface. We achieved standing,
walking, sitting, standing up, and object pickup. We are
particularly proud of integrating the physical robot with
a digital twin that supports real-time pose synchronization,
motion control, and IMU, ToF, and light data visualization.

Through this project, we gained practical experience in
embedded systems, sensor processing, serial communication,
AI model deployment, and hardware–software integration.
We also learned that developing individual subsystems is
very different from integrating them into a complete,
functional robotic system.

One major design change was using the Radxa 3E for AI
inference because the ATmega328 could not run the model
at the required speed. The ATmega328 was instead used for
low-level hardware control. Achieving stable bipedal motion,
maintaining reliable servo communication, and dealing with
unexpected power-loss and reboot events were significant
challenges during integration.

If we were to repeat this project, we would begin power
system testing, communication reliability testing, and
subsystem integration earlier. We would also establish a
more systematic validation and data-recording process
throughout development.

The archived evidence supports eight of thirteen requirements,
with one partially met. Including the team-reported
subsequent HRS-05 hardware acceptance, nine requirements
are reported met, one partially met, and three outstanding.

Future work includes improving walking and grasping
reliability, strengthening power and servo-bus stability,
retaining the Sharp hardware test records, completing the
LED status indication, and conducting more quantitative
tests of motion performance and safety-response timing.

## References

- [Project repository](https://github.com/upenn-embedded/ese5190f26-finalproject-t29)
- [MuJoCo documentation](https://mujoco.readthedocs.io/)
- [Sharp GP2Y0A21YK0F datasheet](https://global.sharp/products/device/lineup/data/pdf/datasheet/gp2y0a21yk_e.pdf)
