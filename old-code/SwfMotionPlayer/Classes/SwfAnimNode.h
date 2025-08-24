#ifndef __SwfAnimNode__
#define __SwfAnimNode__

#include "cocos2d.h"
#include "Object.h"

USING_NS_CC;
using namespace std;

class SwfAnimNodeListener
{
public:
    virtual void OnSwfAnimSectionEnd(int theId, std::string theLabelName, CCNode* node){}
    virtual void OnSwfAnimKeyframe(int theId, std::string theLabelName, CCNode* node, const char* label){}
};

class SwfAnimMatrix : public CCObject
{
public:
    CREATE_OBJ(SwfAnimMatrix);
    CC_SYNTHESIZE_PASS_BY_REF(string, mcName, McName);
    CC_SYNTHESIZE_PASS_BY_REF(string, blendMode, BlendMode);
    //
    CC_SYNTHESIZE_PASS_BY_REF(float, a, A);
    CC_SYNTHESIZE_PASS_BY_REF(float, b, B);
    CC_SYNTHESIZE_PASS_BY_REF(float, c, C);
    CC_SYNTHESIZE_PASS_BY_REF(float, d, D);
    CC_SYNTHESIZE_PASS_BY_REF(float, tx, Tx);
    CC_SYNTHESIZE_PASS_BY_REF(float, ty, Ty);
    //
    CC_SYNTHESIZE_PASS_BY_REF(float, w, W);
    CC_SYNTHESIZE_PASS_BY_REF(float, h, H);
    CC_SYNTHESIZE_PASS_BY_REF(float, x, X);
    CC_SYNTHESIZE_PASS_BY_REF(float, y, Y);

    GLfloat _colorTransform[8];
};

class SwfMotionData : public CCObject
{
public:
    CREATE_OBJ(SwfMotionData);
    CC_SYNTHESIZE_RETAIN(CCArray*, frames, Frames);
    CC_SYNTHESIZE_RETAIN(CCArray*, labels, Labels);
    CC_SYNTHESIZE_RETAIN(CCDictionary*, labelEnds, LabelEnds);
    CC_SYNTHESIZE_PASS_BY_REF(int, totalFrame, TotalFrame);
    CC_SYNTHESIZE_PASS_BY_REF(float, parSec, ParSec);
    CC_SYNTHESIZE_PASS_BY_REF(float, stageWidth, StageWidth);
    CC_SYNTHESIZE_PASS_BY_REF(float, stageHeight, StageHeight);
};

class SwfMotionCache
{
public:
    static SwfMotionCache* getInstance();
    CCDictionary* datas;
private:
    SwfMotionCache();
    static SwfMotionCache* instance;
};

class SwfAnimNode : public CCSprite
{
public:
    static void preload(const char* motFile);
    static void unload(const char* motFile);
    static SwfAnimNode* create(const char* motFile, const char* imgKey, CCDictionary* spriteDic, int theId, SwfAnimNodeListener *theListener);
    static SwfAnimNode* create(const char* motFile, const char* imgKey, int theId, SwfAnimNodeListener *theListener);
    static SwfAnimNode* create(const char* motFile, CCDictionary* spriteDic, int theId, SwfAnimNodeListener *theListener);
    static SwfAnimNode* create(const char* motFile, int theId, SwfAnimNodeListener *theListener);
    virtual ~SwfAnimNode();
    void draw();
    void update(float dt);
    void play(const char* motFile, bool isLoop=false, float delay=0);
    void play(bool isLoop=false, float delay=0);
    void pause();
    void resume();
    void addSpriteDic(CCDictionary* spriteDic);
    void addFront(CCNode* node);
    void addBack(CCNode* node);
    CC_SYNTHESIZE_RETAIN(SwfMotionData*, swfMotionData, SwfMotionData);

protected:
    bool initialize(const char* imgKey, const char* motFile, CCDictionary* spriteDic, int theId, SwfAnimNodeListener *theListener);
    void playFinished(CCNode* sender);
    void keyframe(CCNode* sender, void *d);
    void load();
    virtual void createSprite(SwfAnimMatrix* matrix);
    bool hasFile(std::string theFileFullPath);
 
    SwfAnimNodeListener* listener;
    string motFile;
    string imgKey;
    string imgPath;
    bool isUsePlist;
    int theId;

    CCDictionary* mcs;
    int playFrame;
    int currentFrame;
    float currentTotalSec;
    bool isPlay;
    bool isLoop;
    CCDictionary* spriteDic;

    string tempMotFile;
    bool isTempLoop;
    
    CCNode* mainNode;
    CCNode* frontNode;
    CCNode* backNode;
};

#endif /* defined(__SwfAnimNode__) */
