#ifndef __Diva__FilePathUtil__
#define __Diva__FilePathUtil__

#include "cocos2d.h"

USING_NS_CC;
using namespace std;

class FilePathUtil {
public:
    // ローカル保存領域
    static string makeCacheStoragePath(const char* dir, const char* fileName);
    // ローカル保存領域パスのみ
    static string getCacheStoragePath();
};

#endif /* defined(__Diva__FilePathUtil__) */
