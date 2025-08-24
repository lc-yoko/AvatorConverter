# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AvatorConverter is a character animation conversion tool that processes SWF-based motion data and avatar assets. The project works with motion files (.mot), sprite sheets (.plist/.png), and converts them for use in game engines, particularly Cocos2D-X based applications.

## Project Structure

The repository contains two main sections:

- **data/avatar/**: Contains processed avatar assets organized by character ID (ava000_1, ava001_1, etc.)
  - Each avatar directory contains motion files (.mot) for different actions: attack_a, attack_b, damage, fight, guard, idle, idle_b, walk, weak
  - **img/**: Contains sprite sheet data (.plist) and texture atlas (.png) for each character

- **old-code/**: Contains the original Cocos2D-X implementation
  - **SwfMotionPlayer/**: Cocos2D-X project for playing SWF-based motion animations
  - **cocos2d-x-2.2.6/**: Full Cocos2D-X framework (version 2.2.6)

## Core Architecture

The animation system consists of several key components:

### SwfAnimNode System
- **SwfAnimNode**: Main animation node class that handles motion playback
- **SwfMotionData**: Container for motion data including frames, labels, and timing
- **SwfAnimMatrix**: Transformation matrix data for sprite positioning and effects
- **SwfMotionCache**: Singleton cache system for loading and managing motion data

### Motion Data Processing
- Motion files (.mot) contain binary animation data
- Each motion references sprite data through .plist files
- Animation sections are labeled and can be played individually or looped
- Support for color transforms, blend modes, and matrix transformations

### File Structure Conventions
- Avatar IDs follow pattern: ava###_# (e.g., ava000_1, ava001_1)
- Motion files named: {action}_{avatar_id}.mot
- Image data: {avatar_id}.plist and {avatar_id}.png in img/ subdirectory

## Development Environment

### Original Build System (Cocos2D-X)
The old-code contains a complete Cocos2D-X 2.2.6 setup with:
- iOS project configuration in `proj.ios/`
- Environment variable COCOS2DX must point to Cocos2D-X root directory
- Build scripts: `init_proj.sh` and `update_proj.sh` for project management

### Current State
The main directory appears to be prepared for a new implementation but lacks active source code or build configuration. Development should focus on creating a modern conversion pipeline for the motion data.

## Data Format Notes

### Motion Files (.mot)
- Binary format containing frame-by-frame animation data
- Include timing information (parSec - frames per second)
- Stage dimensions (stageWidth, stageHeight)
- Label-based section markers for animation segments

### Sprite Data
- Uses Cocos2D-X .plist format for sprite frame definitions
- Paired with texture atlas .png files
- Contains UV coordinates and frame boundaries for each sprite

## Key Classes to Understand

When working with animation code:
- `SwfAnimNode`: Primary interface for animation playback
- `SwfMotionData`: Data structure containing all motion information
- `SwfAnimNodeListener`: Callback interface for animation events (section ends, keyframes)
- `SwfMotionCache`: Resource management and loading system