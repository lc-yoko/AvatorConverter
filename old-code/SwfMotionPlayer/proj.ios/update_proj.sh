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

$SED "s,${COCOS2DX},COCOS2DX_ROOT,g" ${PBXPROJ_FILE} > ${PBXPROJ_TEMPLATE}
