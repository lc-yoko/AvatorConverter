#ifndef Diva_AppMacro_h
#define Diva_AppMacro_h

#include "FilePathUtil.h"

// path
#define STORAGE_PATH(__DIR, __FILE_PATH) (FilePathUtil::makeCacheStoragePath(__DIR, __FILE_PATH).c_str())
#define CARD_PATH(__CARD_MAST_ID) (FilePathUtil::getCardPath(__CARD_MAST_ID).c_str())
#define CARD_L_PATH(__CARD_MAST_ID) (FilePathUtil::getCardLPath(__CARD_MAST_ID).c_str())
#define JOB_PATH(__JOB_MAST_CD) (FilePathUtil::getJobPath(__JOB_MAST_CD).c_str())
#define JOB_THUMB_PATH(__JOB_MAST_CD) (FilePathUtil::getJobThumbnailPath(__JOB_MAST_CD).c_str())
#define JOB_THUMB_PATH_M(__JOB_MAST_CD) (FilePathUtil::getJobThumbnailMPath(__JOB_MAST_CD).c_str())
#define JOB_RANK_PATH(__JOB_RANK_ENUM) (FilePathUtil::getJobRankPath(__JOB_RANK_ENUM).c_str())
#define REGALIA_PATH(__REGALIA_MAST_CD) (FilePathUtil::getRegaliaPath(__REGALIA_MAST_CD).c_str())

#define POSITION_BG_PATH(__JOB_POST_ENUM) (FilePathUtil::getPostionBgPath(__JOB_POST_ENUM).c_str())
#define POSITION_MARK_PATH(__JOB_POST_ENUM) (FilePathUtil::getPostionMarkPath(__JOB_POST_ENUM).c_str())

// posision
#define DIFF_Y memoryStorageGetFloat(MEM_KEY_DIFF_Y)
#define VISIBLE_SIZE_W 640
#define VISIBLE_SIZE_H 960
#define ccpFix(__X__,__Y__) cocos2d::CCPointMake((float)(__X__), (float)(__Y__+ memoryStorageGetFloat(MEM_KEY_DIFF_Y)))
#define CCP_CENTER ccpFix(VISIBLE_SIZE_W/2, VISIBLE_SIZE_H/2)

#if (CC_TARGET_PLATFORM == CC_PLATFORM_IOS)
#define ccpFont(__X__, __Y__, __SIZE) cocos2d::CCPointMake((float)(__X__), (float)(__Y__))
#define ccpFontFix(__X__, __Y__, __SIZE) cocos2d::CCPointMake((float)(__X__), (float)(__Y__+ memoryStorageGetFloat(MEM_KEY_DIFF_Y)))
#else
#define ccpFont(__X__, __Y__, __SIZE) cocos2d::CCPointMake((float)(__X__), (float)(__Y__+ __SIZE*0.2))
#define ccpFontFix(__X__, __Y__, __SIZE) cocos2d::CCPointMake((float)(__X__), (float)(__Y__+ memoryStorageGetFloat(MEM_KEY_DIFF_Y) + __SIZE*0.2))
#endif

#define RATIO (cocos2d::CCEGLView::sharedOpenGLView()->getDesignResolutionSize().width / 320)


#endif
