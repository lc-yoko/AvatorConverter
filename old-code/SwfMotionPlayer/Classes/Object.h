#ifndef __Object__
#define __Object__

#include "cocos2d.h"

using namespace cocos2d;
using namespace std;

#define CREATE_OBJ(__TYPE__) \
static __TYPE__* create() \
{ \
__TYPE__ *pRet = new __TYPE__(); \
if (pRet != NULL) \
{ \
pRet->autorelease(); \
return pRet; \
} \
CC_SAFE_DELETE(pRet); \
return pRet; \
}

#define CREATE_OBJ_RETAIN(__TYPE__) \
static __TYPE__* create() \
{ \
__TYPE__ *pRet = new __TYPE__(); \
if (pRet != NULL) \
{ \
pRet->retain(); \
pRet->autorelease(); \
return pRet; \
} \
CC_SAFE_DELETE(pRet); \
return pRet; \
}

#endif /* defined(__Object__) */
