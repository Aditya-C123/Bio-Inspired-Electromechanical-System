# Bio-Inspired Robotic Elbow Joint

## Dynamixel Control Experiments for Tendon-Driven Bio-Inspired Actuation

This repository contains the control and experimental code used in the project **"Development and Evaluation of a Bioinspired Joint Mimicking Human Elbow Dynamics."**

The project focuses on designing and evaluating a **bio-inspired robotic elbow joint** that replicates the **antagonistic behavior of human muscles (biceps and triceps)** using a **tendon-spring mechanism driven by Dynamixel motors**.

This repository includes implementations of multiple **control strategies** used to evaluate the robotic joint under different experimental conditions.

---

# Project Overview

Traditional rigid robotic joints often lack the compliance and adaptability seen in biological systems. This project explores how **bio-inspired actuation mechanisms** can improve robotic motion, adaptability, and safety.

The robotic elbow joint is developed using:

- a **1-DOF revolute joint**
- **antagonistic tendon-spring actuation**
- **Dynamixel servo motors**
- **closed-loop feedback control**

The platform enables testing and evaluation of multiple control strategies for motion accuracy, compliance, and system stability.

---

# System Architecture

The robotic system integrates mechanical, electronic, and control subsystems.

## Mechanical System

- 3D-printed PLA arm segments
- revolute elbow joint
- tendon-pulley actuation mechanism
- spring elements providing compliance

## Actuation System

Two Dynamixel motors drive antagonistic tendons that emulate **muscle contraction and relaxation**.

## Controller

The control system consists of:

- Raspberry Pi as the main controller
- U2D2 interface for Dynamixel communication
- Dynamixel SDK for motor control and feedback acquisition

## Feedback Signals

The Dynamixel motors provide internal sensor feedback including:

- joint position
- motor velocity
- motor current / load

These feedback signals enable **real-time monitoring and control** of the robotic joint.

---

# Control Strategies Implemented

The robotic joint was evaluated using different control approaches.

## 1. Open-Loop Control (No Control)

In this mode, the motor receives a target command without any external feedback correction.

### Characteristics

- simple feedforward control
- no disturbance rejection
- used as a baseline experiment

---

## 2. Tension Feedback Control

This control strategy adjusts motor commands based on tendon tension or motor load feedback.

### Purpose

- maintain balanced antagonistic tendon forces
- improve motion stability
- reduce oscillations in tendon-driven actuation

---

## 3. Impedance Control

Impedance control introduces compliant behavior by regulating the dynamic relationship between torque and motion.

### Control Law

`τ = k(xd − x) + b(ẋd − ẋ)`

Where:

- `τ` = commanded torque
- `k` = stiffness coefficient
- `b` = damping coefficient
- `x` = current joint position
- `xd` = desired joint position

This allows the robotic joint to behave like a **virtual spring-damper system**, similar to biological muscle behavior.

---
