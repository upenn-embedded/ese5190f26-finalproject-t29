# Final Project

**Team Number: T29**

**Team Name: YELLOW DUCK**

| Team Member Name | Email Address                    |
| ---------------- | -------------------------------- |
| [Zichao Di]      | [zhichaod@engineering.upenn.edu] |
| [Lingran Zhang]  | [lingranz@engineering.upenn.edu] |
| [Yixuan Ji]      | [ji6@engineering.upenn.edu]      |

**GitHub Repository URL:** [Yellow Duck Robot Repository](https://github.com/upenn-embedded/ese5190f26-finalproject-t29)

**GitHub Pages Website URL:** To be published for the final submission.

> **Final design update:** The final prototype uses a Radxa 3E for AI model inference and an ATmega328-series AVR for low-level control. The selected inputs are the LSM6DSV IMU, BH1750 digital light sensor, and Sharp GP2Y0A21YK0F analog distance sensor; the outputs include serial bus servos and an application-controlled LED. The Sharp sensor passed team testing. The final robot supports standing, walking, sitting, standing up, and object pickup, with a browser-based control and monitoring dashboard. The final technical topics are noise filtering and signal conditioning, interrupts, and AI model deployment. See the Final Report for the latest results and evidence limitations. Earlier design plans and MVP results are retained as historical records, not statements of the final configuration.

## Final Project Proposal

> **Historical design note:** At the proposal/MVP planning stage, the original light-based stop/resume and status-indicator functions were replaced in the plan by VL53L5CX ToF obstacle detection and a sit-to-stand motion goal. This plan was subsequently revised. Sections 3, 5, and 6 below describe the updated architecture and requirements; the other proposal subsections retain the earlier design targets. See the Final Report for the latest implementation and validation status.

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

```mermaid
flowchart LR
    HOST["Radxa 3E (Linux Host)<br/>AI Model Inference<br/>Joint Target Generation"]

    MCU["AVR ATmega328 Series<br/>Bare-metal C<br/>Sensor Acquisition<br/>Motion Control and Safety"]

    IMU["LSM6DSV IMU"]
    LIGHT["BH1750<br/>Digital Light Sensor"]
    IR["Sharp GP2Y0A21YK0F<br/>Analog Distance Sensor"]

    HAT["HAT / Servo Interface"]
    SERVO["10 Leg Servos<br/>5 per Leg"]
    LED["LED Status Indicator<br/>2-second Illumination"]
    POWER["Battery / Power Board"]

    HOST <-->|SPI| MCU
    IMU -->|I2C| MCU
    LIGHT -->|I2C| MCU
    IR -->|Analog Voltage / ADC| MCU

    MCU <-->|USART / Half-duplex| HAT
    HAT <--> SERVO
    MCU -->|Control Signal| LED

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
| Sharp GP2Y0A21YK0F Infrared Distance Sensor | Provides analog voltage readings for obstacle distance estimation and safe stopping when a valid estimated distance is below 0.30 m. | Analog voltage output to MCU ADC |
| LED Status Indicator | Provides visual status indication by illuminating for 2 seconds each time the robot returns to its initial state, then automatically turning off. | MCU control signal |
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
      <td>Open requirement: an analog sensor and ADC input must still be identified and validated</td>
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
      <td>Direct configuration of GPIO, timers, interrupts, and communication peripherals; ADC implementation pending analog sensor selection</td>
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

The current hardware requirements are numbered consecutively. The selected devices for the analog-input and second-output requirements are the Sharp GP2Y0A21YK0F sensor and the LED, respectively. Their validation status is documented in the Final Report.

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
- Resolve and validate the outstanding course requirements for an analog input and a second output device class.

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

### 1. Topics 

- **Interrupts:** Interrupt-driven firmware is part of the low-level control design for time-sensitive tasks on the ATmega328. The final interrupt configuration and response timing have not been separately documented.
- **Noise Filtering and Signal Conditioning:** Sensor processing supports attitude estimation and reliable distance measurements. The specific final filtering implementation and its quantitative performance have not been separately documented.
- AI Model Deployment:** The Radxa 3E runs the AI motion policy and generates joint position targets because the ATmega328 cannot execute the model at the required speed.

### 2. Output Device 

The robot uses two output-device classes: serial bus servos and an LED. Ten leg servos (five per leg) provide coordinated standing, walking, sitting, and standing-up movements. The robot also performs object pickup. The LED is designed to illuminate for two seconds each time the robot returns to its initial state and then turn off automatically.

### 3. Input Device

The LSM6DSV IMU measures acceleration and angular velocity for attitude estimation and balance monitoring. The BH1750 measures ambient light intensity and detects covering of the sensor. The Sharp infrared distance sensor provides obstacle-distance information. The website visualizes IMU, light, and ToF data in dedicated panels.

### 4. Analog Sensing

The Sharp GP2Y0A21YK0F infrared distance sensor operates from a regulated 5 V supply and provides an analog voltage to the ATmega328 ADC. The system uses this signal to estimate obstacle distance. The sensor passed team testing (HRS-05); individual reference-distance measurements and errors were not recorded in this report. This analog input is separate from the digital ToF visualization panel on the website.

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
| ToF Data Visualization | Displays obstacle distance, obstacle zones, update rate, and a color-coded 8 × 8 distance heatmap. The VL53L5CX panel is shown in Demo mode; live ToF integration is not established by the screenshot. The Sharp analog sensor is a separate tested ADC input. |
| IMU Data Visualization | Displays roll, pitch, total tilt, acceleration, angular velocity, and gravity direction, with time-series plots for monitoring motion and balance. |
| BH1750 Light Data Visualization | Displays light intensity in lux, ambient baseline, cover threshold, and cover duration, with a light intensity plot. The interface supports a two-second cover-to-home command. |
| Connection and Status | Provides WebSocket connection controls and displays servo voltage, joint feedback, telemetry, and control-loop status. |

Demo mode uses synthetic data without sending servo commands, while Live mode is used for robot communication. The dashboard displays 14 joint feedback channels, including the ten leg joints specified in HRS-01. The dashboard screenshot below shows the interface in Demo mode. This local control website is separate from the public GitHub Pages project report.

![MicroDuck Control Website — dashboard in Demo mode](images/final/microduck_dashboard.png)

### SRS and HRS Validation Summary

**SRS:** MuJoCo keyboard-controlled motion was verified (SRS-04). Historical telemetry showed attitude update rates of 48.88–50.00 Hz and inclination-protection events near 20 degrees (SRS-02 and SRS-03), providing partial evidence for the software requirements. Startup duration, exact IMU update timing, stopping latency, BH1750 acquisition, and LED timing have not been fully documented in separate final tests. See [MVP SRS Validation](#4-srs-validation) for earlier evidence.

**HRS:** The ten-leg-servo mounting arrangement was verified (HRS-01), and the team demonstrated at least ten consecutive steps and 30 seconds of standing (HRS-03 and HRS-04). The Sharp sensor passed team testing (HRS-05). Complete quantitative records for the distance accuracy criterion, multi-servo reliability, paired light readings, and LED indication are not available. See [MVP HRS Validation](#5-hrs-validation) for earlier evidence. The original SRS and HRS tables remain unchanged.

### Conclusion

Our final project combines bipedal locomotion, object pickup, embedded control, AI model deployment, and a browser-based monitoring interface. We achieved standing, walking, sitting, standing up, and object pickup, while the website enables motion control, live pose synchronization, and IMU, ToF, and light data visualization. The main challenge was achieving stable motion while integrating hardware and software. Using the Radxa 3E for AI inference and the ATmega328 for low-level control addressed the model's computational requirements. Through this project, we gained practical experience in embedded systems, sensor processing, serial communication, and hardware–software integration. Future work includes improving motion reliability, grasping, and quantitative safety validation.

## References

- [Project repository](https://github.com/upenn-embedded/ese5190f26-finalproject-t29)
- [MuJoCo documentation](https://mujoco.readthedocs.io/)
