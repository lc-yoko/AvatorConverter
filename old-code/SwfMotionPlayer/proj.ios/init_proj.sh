#! /usr/bin/env sh

PROJECT_NAME="SwfMotionPlayer"
XCODEPROJ_DIR=$(ls -1d ${PWD}/$PROJECT_NAME.xcodeproj)
PBXPROJ_FILE=${XCODEPROJ_DIR}/project.pbxproj
PBXPROJ_TEMPLATE=${XCODEPROJ_DIR}/project.pbxproj.template
SED=$(which sed)

if [ ! -f ${SED} ]; then
  echo "Please install 'sed'"
  exit 1;
fi

if [ -z ${COCOS2DX} ]; then
  echo "Please define 'COCOS2DX'"
  exit 1
fi

$SED "s,COCOS2DX_ROOT,${COCOS2DX},g" ${PBXPROJ_TEMPLATE} > ${PBXPROJ_FILE}

