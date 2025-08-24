#ifndef __Diva__MemoryStorage__
#define __Diva__MemoryStorage__

#include "cocos2d.h"

USING_NS_CC;

enum MemoryStorageKeyEnum {
    MEM_KEY_DIFF_Y,
    MEM_KEY_BGM,
    MEM_KEY_RUNNING_SCENE
};

// setter
void memoryStorageSetInt(MemoryStorageKeyEnum key, int value);

void memoryStorageSetFloat(MemoryStorageKeyEnum key, float value);

void memoryStorageSetBool(MemoryStorageKeyEnum key, bool value);

void memoryStorageSetString(MemoryStorageKeyEnum key, const char* value);

void memoryStorageSetItem(MemoryStorageKeyEnum key, CCObject *value);

// getter
int memoryStorageGetInt(MemoryStorageKeyEnum key);

float memoryStorageGetFloat(MemoryStorageKeyEnum key);

bool memoryStorageGetBool(MemoryStorageKeyEnum key);

const char* memoryStorageGetString(MemoryStorageKeyEnum key);

CCObject* memoryStorageGetItem(MemoryStorageKeyEnum key);

// remove
void memoryStorageRemoveItem(MemoryStorageKeyEnum key);


class MemoryStorage
{
public:
    static MemoryStorage* sharedMemoryStorage();
    CCDictionary* datas;
private:
    MemoryStorage();
    static MemoryStorage* instance;
    void initialize();
};

#endif /* defined(__Diva__MemoryStorage__) */