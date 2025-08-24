#include "MemoryStorage.h"

// setter
void memoryStorageSetInt(MemoryStorageKeyEnum key, int value){
    memoryStorageSetItem(key, CCInteger::create(value));
}

void memoryStorageSetFloat(MemoryStorageKeyEnum key, float value){
    memoryStorageSetItem(key, CCFloat::create(value));
}

void memoryStorageSetBool(MemoryStorageKeyEnum key, bool value){
    memoryStorageSetItem(key, CCBool::create(value));
}

void memoryStorageSetString(MemoryStorageKeyEnum key, const char* value){
    memoryStorageSetItem(key, CCString::create(value));
}

void memoryStorageSetItem(MemoryStorageKeyEnum key, CCObject *value){
    MemoryStorage* instance = MemoryStorage::sharedMemoryStorage();
    instance->datas->setObject(value, key);
}

// getter
int memoryStorageGetInt(MemoryStorageKeyEnum key){
    CCInteger* item = (CCInteger*)memoryStorageGetItem(key);
    if(item==NULL) return 0;
    return item->getValue();
}

float memoryStorageGetFloat(MemoryStorageKeyEnum key){
    CCFloat* item = (CCFloat*)memoryStorageGetItem(key);
    if(item==NULL) return 0;
    return item->getValue();
}

bool memoryStorageGetBool(MemoryStorageKeyEnum key){
    CCBool* item = (CCBool*)memoryStorageGetItem(key);
    if(item==NULL) return false;
    return item->getValue();
}

const char* memoryStorageGetString(MemoryStorageKeyEnum key){
    CCString* item = (CCString*)memoryStorageGetItem(key);
    if(item==NULL) return "";
    return item->getCString();
}

CCObject* memoryStorageGetItem(MemoryStorageKeyEnum key ){
    MemoryStorage* instance = MemoryStorage::sharedMemoryStorage();
    return instance->datas->objectForKey(key);
}

// remove
void memoryStorageRemoveItem(MemoryStorageKeyEnum key ){
    MemoryStorage* instance = MemoryStorage::sharedMemoryStorage();
    instance->datas->removeObjectForKey(key);
}


MemoryStorage* MemoryStorage::instance = NULL;

MemoryStorage::MemoryStorage()
{
}

MemoryStorage* MemoryStorage::sharedMemoryStorage()
{
    if(instance == NULL)
    {
        instance = new MemoryStorage();
        instance->datas = CCDictionary::create();
        instance->datas->retain();
    }
    return instance;
}

void MemoryStorage::initialize(){

}
