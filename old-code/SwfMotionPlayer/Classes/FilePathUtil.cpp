#include "FilePathUtil.h"

// ローカル保存領域
string FilePathUtil::makeCacheStoragePath(const char* dir, const char* fileName){
    string path = getCacheStoragePath();
    path.append(dir);
    path.append("/");
    path.append(fileName);
    return path;
}

// ローカル保存領域パス
string FilePathUtil::getCacheStoragePath(){
    // TODO
    //string path = CCFileUtils::sharedFileUtils()->getWritablePath();
    string path = "storage/";
    return path;
}

