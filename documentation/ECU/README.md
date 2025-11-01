# Engine Simulation and ECU Parameter Reference

This document defines all core, extended, and derived parameters used in engine and ECU simulation.  
It establishes how physical, thermodynamic, and control variables interact to determine performance outputs.

---

## 1. Engine Architecture Parameters

| Parameter | Description | Units | Relationships |
|------------|--------------|--------|----------------|
| Cylinder Count | Number of combustion chambers; affects firing frequency and torque smoothness. | count | Displacement, RPM, Firing Interval |
| Bore | Diameter of each cylinder; determines air/fuel charge capacity. | mm | Stroke, Displacement |
| Stroke | Distance the piston travels; influences torque characteristics and RPM limit. | mm | Bore, Piston Speed, Torque Curve |
| Displacement | Total swept volume across all cylinders. | cc / L | Bore, Stroke, Cylinder Count |
| Compression Ratio | Ratio of cylinder volume at BDC to TDC; impacts efficiency and detonation limit. | ratio | Fuel Octane, Timing, Boost |
| Valve Count | Valves per cylinder; determines airflow efficiency. | count | Volumetric Efficiency |
| Cam Lift / Duration | Governs valve opening area and duration. | mm / ° | Torque Curve, VE |
| Cam Phasing / VVT | Variable valve timing offset; alters overlap and efficiency. | ° | Torque, Efficiency |
| Intake Manifold Volume | Plenum capacity; influences throttle response and resonance. | L | AFR, Load |
| Exhaust Header Geometry | Primary length and diameter; controls scavenging and torque band. | mm | Backpressure, Torque Curve |
| Crankshaft Inertia | Rotational inertia; affects RPM response. | kg·m² | RPM Acceleration |
| Piston Mass | Moving mass per piston; impacts friction and redline potential. | g | Friction, Inertia |
| Connecting Rod Ratio | Rod length divided by stroke; affects side loading. | ratio | Friction, RPM Limit |
| Cooling Efficiency | Thermal rejection capability of the cooling system. | % | Thermal Stability |

---

## 2. ECU and Control Parameters

### Fuel Control

| Parameter | Description | Units | Dependencies |
|------------|--------------|--------|---------------|
| Air-Fuel Ratio (AFR) | Ratio of air mass to fuel mass. | ratio | Load, Boost |
| Lambda | AFR normalized to stoichiometric reference. | — | AFR |
| Injector Flow Rate | Maximum injector output. | cc/min | Fuel Map, AFR |
| Injector Pulse Width | Time injectors remain open. | ms | Load, RPM |
| Fuel Pressure | Injector rail pressure. | psi / bar | Flow Rate |
| Fuel Octane Rating | Resistance to knock. | RON / AKI | Compression, Timing |
| Fuel Cut | ECU function halting fuel at set RPM or conditions. | — | RPM, Throttle State |

### Ignition Control

| Parameter | Description | Units | Dependencies |
|------------|--------------|--------|---------------|
| Ignition Advance | Timing of spark relative to top-dead-center. | °BTDC | Knock, RPM |
| Knock Retard | Timing reduction under detonation conditions. | ° | Knock Detection |
| Idle Timing | Spark timing at idle. | ° | Idle Stability |
| Ignition Dwell | Coil charge time. | ms | Voltage |
| Cranking Timing | Spark timing during startup. | ° | RPM < 500 |

### Airflow and Boost Control

| Parameter | Description | Units | Dependencies |
|------------|--------------|--------|---------------|
| Boost Target | Desired manifold pressure. | psi / bar | Load, Boost Map |
| Wastegate Duty | Wastegate valve control percentage. | % | Target Boost |
| Turbo Efficiency | Compressor efficiency at operating point. | % | Boost, Turbo Speed |
| Intercooler Efficiency | Intake temperature reduction percentage. | % | Ambient Temp |
| Throttle Position | Driver input mapped to throttle angle. | % | Load |
| MAF Sensor Reading | Airflow mass rate. | g/s | AFR, Load |
| MAP Sensor Reading | Manifold pressure. | kPa | Boost, Load |
| Intake Air Temperature | Air temperature entering cylinders. | °C | Density, Knock Margin |
| EGR Rate | Percentage of exhaust recirculated. | % | Emissions, Knock |

### System Control

| Parameter | Description | Units | Dependencies |
|------------|--------------|--------|---------------|
| ECU Voltage | Supply voltage for sensors and actuators. | V | Sensor Accuracy |
| O2 Sensor Voltage | Feedback signal from exhaust. | V | AFR Correction |
| Closed Loop Mode | ECU AFR correction enabled flag. | — | O2 Feedback |
| PID Gains | Control loop coefficients (P, I, D). | — | System Response |
| Sampling Rate | ECU update frequency. | Hz | Control Stability |

---

## 3. Driveline and Vehicle Parameters

| Parameter | Description | Units | Dependencies |
|------------|--------------|--------|---------------|
| Gear Ratios | Ratio between engine and wheel speeds per gear. | ratio | Wheel Torque |
| Final Drive Ratio | Differential torque multiplier. | ratio | Acceleration |
| Drivetrain Loss | Fractional power loss through transmission. | % | Wheel Power |
| Tire Radius | Effective rolling radius. | m | Speed, Acceleration |
| Vehicle Mass | Combined weight of vehicle and occupants. | kg | Acceleration |
| Drag Coefficient | Aerodynamic efficiency factor. | — | Top Speed |
| Frontal Area | Cross-sectional frontal area. | m² | Drag Force |
| Rolling Resistance | Coefficient for tire drag. | — | Efficiency |
| Downforce Coefficient | Aerodynamic load coefficient. | — | Grip |
| Weight Distribution | Front-to-rear mass ratio. | % | Traction, Handling |

---

## 4. Environmental Parameters

| Parameter | Description | Units | Dependencies |
|------------|--------------|--------|---------------|
| Ambient Temperature | Affects air density and combustion temperature. | °C | Air Density |
| Barometric Pressure | Atmospheric pressure; altitude-dependent. | kPa | Air Density |
| Humidity | Percentage of water vapor in air. | % | Combustion Efficiency |
| Air Density | Derived from temperature and pressure. | kg/m³ | Torque Output |
| Fuel Temperature | Affects fuel density and injector flow. | °C | AFR Stability |

---

## 5. Sensor Parameters

| Sensor | Measurement | Application |
|---------|--------------|-------------|
| MAF | Airflow rate | Load Calculation |
| MAP | Manifold pressure | Boost Control |
| TPS | Throttle position | Load, Acceleration |
| O2 | Exhaust oxygen content | AFR Feedback |
| Knock | Engine detonation | Timing Control |
| IAT | Intake temperature | Density Correction |
| ECT | Coolant temperature | Warmup Control |
| Oil Pressure | Lubrication system pressure | Safety Cutoff |
| Crankshaft Position | Rotational position | Timing, Fuel Injection |
| Camshaft Position | Phase detection | Sequential Injection |

---

## 6. Derived Relationships

| Output | Formula | Description |
|---------|----------|-------------|
| Indicated Torque (Nm) | (IMEP × Displacement × Cylinders) / (4π) | Torque from cylinder pressure |
| Brake Torque (Nm) | Indicated Torque × (1 - Friction Loss) | Usable output torque |
| Power (kW) | Torque × RPM × (2π / 60) | Rotational power |
| BSFC | Fuel Flow / Power | Efficiency metric |
| Volumetric Efficiency | Actual Airflow / Theoretical Airflow | Cylinder filling ratio |
| Boost Pressure | MAP - Ambient Pressure | Forced induction pressure |
| Drag Force | 0.5 × ρ × Cd × A × v² | Aerodynamic resistance |
| Rolling Resistance | Crr × Mass × g | Tire frictional loss |
| Wheel Torque | Engine Torque × Gear × Final Drive × (1 - Loss) | Torque at wheels |
| Acceleration | (Wheel Torque / Tire Radius) / Mass - (Drag + Rolling) / Mass | Longitudinal acceleration |
| Top Speed | Power = Drag × Velocity | Theoretical speed equilibrium |

---

## 7. Advanced Parameters

| Parameter | Description | Domain |
|------------|--------------|--------|
| Knock Threshold | Sensitivity limit for detonation detection. | Ignition |
| Spark Energy | Coil discharge output energy. | Ignition |
| Lambda Correction | Closed-loop AFR adjustment factor. | Fuel Control |
| Turbo Spool Rate | Time constant to reach target boost. | Boost |
| Wastegate Creep Offset | Compensation for valve leakage. | Boost |
| Temperature Compensation Map | Adjusts fueling and timing by temperature. | Environment |
| Launch Control RPM | RPM hold for launch mode. | Performance |
| Traction Slip Target | Wheel slip ratio target for traction control. | Vehicle Dynamics |
| Rev Match Offset | Target RPM differential for downshifts. | ECU Logic |
| Torque Request Map | Pedal position to torque request relationship. | Control |
| Engine Friction Map | Torque loss vs RPM curve. | Efficiency |
| Compressor Map | Turbo efficiency vs flow and pressure ratio. | Boost |
| AFR Target Map | Desired AFR vs load and RPM. | Fuel Control |
| Thermal Efficiency Map | Ratio of chemical to mechanical energy. | Combustion |

