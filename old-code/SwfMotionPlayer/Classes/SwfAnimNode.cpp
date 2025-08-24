#include "SwfAnimNode.h"
#include "ByteReader.h"
#include "zlib.h"

SwfMotionCache* SwfMotionCache::instance = NULL;

SwfMotionCache::SwfMotionCache(){}

SwfMotionCache* SwfMotionCache::getInstance()
{
    if(instance == NULL)
    {
        instance = new SwfMotionCache();
        instance->datas = CCDictionary::create();
        instance->datas->retain();
    }
    return instance;
}

void SwfAnimNode::preload(const char* motFile){
    if(SwfMotionCache::getInstance()->datas->objectForKey(motFile)!=NULL){
        return;
    }

    unsigned long fileSize = 0;
    unsigned char *fileBuffer = CCFileUtils::sharedFileUtils()->getFileData(motFile, "rb", &fileSize);
    if(fileBuffer==NULL){
        return;
    }
    
    unsigned long fileSize2 = fileSize * 100;
    char* fileBuffer2 = new char[fileSize2];
    int result = uncompress((unsigned char*)fileBuffer2, &fileSize2, fileBuffer, fileSize);
    if (result != Z_OK) {
        CCLOG("ERROR  %s", motFile);
        return;
    }
    
    ByteReader* aBuffer = new ByteReader((unsigned char*)fileBuffer2, fileSize2);
    SwfMotionData* swfMotionData = SwfMotionData::create();
    swfMotionData->setStageWidth(aBuffer->readShort());
    swfMotionData->setStageHeight(aBuffer->readShort());
    swfMotionData->setParSec(1.0/aBuffer->readShort());
    swfMotionData->setTotalFrame(aBuffer->readShort());
    swfMotionData->setFrames(CCArray::create());
    swfMotionData->setLabelEnds(CCDictionary::create());
    CCArray* labels = CCArray::create();
    for(int i = 0; i < swfMotionData->getTotalFrame(); i++){
        //CCLOG("i %d", i);
        short mode = aBuffer->readShort();
        //CCLOG("mode %d", mode);
        short layerCount = aBuffer->readShort();
        string label = aBuffer->readString();
        labels->addObject(CCString::create(label));

        CCArray* layers = CCArray::create();
        for(int j = 0; j < layerCount; j++){
            float width = 0;
            float height = 0;
            float x = 0;
            float y = 0;
            if(mode < 0){
                width = aBuffer->readFloat();
                height = aBuffer->readFloat();
                x = aBuffer->readFloat();
                y = aBuffer->readFloat();
            }
       
            string mcName = aBuffer->readString();
            string blendMode = aBuffer->readString();
            float matrixA = aBuffer->readFloat();
            float matrixB = aBuffer->readFloat();
            float matrixC = aBuffer->readFloat();
            float matrixD = aBuffer->readFloat();
            float matrixTx = aBuffer->readFloat();
            float matrixTy = aBuffer->readFloat();

            float redMultiplier = aBuffer->readFloat();
            float redOffset = aBuffer->readFloat();
            float greenMultiplier = aBuffer->readFloat();
            float greenOffset = aBuffer->readFloat();
            float blueMultiplier = aBuffer->readFloat();
            float blueOffset = aBuffer->readFloat();
            float alphaMultiplier = aBuffer->readFloat();
            float alphaOffset = aBuffer->readFloat();
  
            SwfAnimMatrix* matrix = SwfAnimMatrix::create();
            matrix->setMcName(mcName);
            matrix->setBlendMode(blendMode);
            matrix->setA(matrixA);
            matrix->setB(matrixB);
            matrix->setC(matrixC);
            matrix->setD(matrixD);
            matrix->setTx(matrixTx);
            matrix->setTy(matrixTy);
            matrix->setW(width);
            matrix->setH(height);
            matrix->setX(x);
            matrix->setY(y);
            matrix->_colorTransform[0] = redMultiplier;
            matrix->_colorTransform[1] = greenMultiplier;
            matrix->_colorTransform[2] = blueMultiplier;
            matrix->_colorTransform[3] = alphaMultiplier;
            matrix->_colorTransform[4] = redOffset;
            matrix->_colorTransform[5] = greenOffset;
            matrix->_colorTransform[6] = blueOffset;
            matrix->_colorTransform[7] = alphaOffset;
            layers->addObject(matrix);
        }
        swfMotionData->getFrames()->addObject(layers);
    }
    swfMotionData->setLabels(labels);
    CCLOG("motFile %s", motFile);
    SwfMotionCache::getInstance()->datas->setObject(swfMotionData, motFile);
    delete aBuffer;
    delete [] fileBuffer2;
    delete [] fileBuffer;
}

void SwfAnimNode::unload(const char* motFile){
    SwfMotionCache::getInstance()->datas->removeObjectForKey(motFile);
}

SwfAnimNode *SwfAnimNode::create(const char* motFile, const char* imgKey, CCDictionary* spriteDic, int theId, SwfAnimNodeListener *theListener){
    SwfAnimNode* swfAnimNode = new SwfAnimNode();
	if (swfAnimNode)
	{
        swfAnimNode->initialize(imgKey, motFile, spriteDic, theId, theListener);
        swfAnimNode->autorelease();
		return swfAnimNode;
	}
	CC_SAFE_DELETE(swfAnimNode);
    return NULL;
}

SwfAnimNode *SwfAnimNode::create(const char* motFile, const char* imgKey, int theId, SwfAnimNodeListener *theListener){
    SwfAnimNode* swfAnimNode = new SwfAnimNode();
	if (swfAnimNode)
	{
        swfAnimNode->initialize(imgKey, motFile, NULL, theId, theListener);
        swfAnimNode->autorelease();
		return swfAnimNode;
	}
	CC_SAFE_DELETE(swfAnimNode);
    return NULL;
}

SwfAnimNode *SwfAnimNode::create(const char* motFile, CCDictionary* spriteDic, int theId, SwfAnimNodeListener *theListener){
    SwfAnimNode* swfAnimNode = new SwfAnimNode();
	if (swfAnimNode)
	{
        swfAnimNode->initialize(NULL, motFile, spriteDic, theId, theListener);
        swfAnimNode->autorelease();
		return swfAnimNode;
	}
	CC_SAFE_DELETE(swfAnimNode);
    return NULL;
}

SwfAnimNode *SwfAnimNode::create(const char* motFile, int theId, SwfAnimNodeListener *theListener){
    SwfAnimNode* swfAnimNode = new SwfAnimNode();
	if (swfAnimNode)
	{
        swfAnimNode->initialize(NULL, motFile, NULL, theId, theListener);
        swfAnimNode->autorelease();
		return swfAnimNode;
	}
	CC_SAFE_DELETE(swfAnimNode);
    return NULL;
}

SwfAnimNode::~SwfAnimNode(){
    mcs->release();
}

bool SwfAnimNode::initialize(const char* imgKey, const char* motFile, CCDictionary* spriteDic, int theId, SwfAnimNodeListener *theListener){
    
    scheduleUpdate();
    
    backNode = CCNode::create();
    addChild(backNode);
    mainNode = CCNode::create();
    addChild(mainNode);
    frontNode = CCNode::create();
    addChild(frontNode);
    
    if(motFile!=NULL){
        this->motFile = motFile;
        preload(motFile);
    }
    
    string motFileStr = motFile;
    int pos = motFileStr.find_last_of("/");
    string path = motFileStr.substr(0, pos+1);
    if(imgKey==NULL){
        this->imgPath = path.c_str();
    }else{
        this->imgKey = imgKey;
        path.append(imgKey);
        path.append("/");
        path.append(imgKey);
        path.append("_");
        this->imgPath = path.c_str();
        //CCLOG("%d", pos);
        //CCLOG("this->imgPath %s", this->imgPath.c_str());
    }
    // plistの有無チェック
    string path2 = motFileStr.substr(pos+1);
    path2 = path2.substr(0, path2.length()-4);
    //CCLOG("path2 %s", path2.c_str());
    string spriteSheetFileFullPath = imgPath;
    spriteSheetFileFullPath.append(path2);
    spriteSheetFileFullPath.append(".plist");
    //CCLOG("spriteSheetFileFullPath %s", spriteSheetFileFullPath.c_str());
    if (hasFile(spriteSheetFileFullPath)) {
        CCSpriteFrameCache::sharedSpriteFrameCache()->addSpriteFramesWithFile(spriteSheetFileFullPath.c_str());
        isUsePlist = true;
    }
    
    this->theId = theId;
    this->listener = theListener;
    mcs = CCDictionary::create();
    mcs->retain();

    this->spriteDic = spriteDic;
    if(spriteDic!=NULL)spriteDic->retain();
    
    return true;
}

bool SwfAnimNode::hasFile(std::string theFileFullPath){
	bool hasFile = false;
	bool shouldPopupNoitify = CCFileUtils::sharedFileUtils()->isPopupNotify();
	CCFileUtils::sharedFileUtils()->setPopupNotify(false);
	unsigned long aSize;
	unsigned char *aDataBuffer = CCFileUtils::sharedFileUtils()->getFileData(theFileFullPath.c_str(), "rb", &aSize);
    if (aDataBuffer != NULL) {
        CC_SAFE_DELETE_ARRAY(aDataBuffer);
        hasFile = true;
    }
	CCFileUtils::sharedFileUtils()->setPopupNotify(shouldPopupNoitify);
    return hasFile;
}

void SwfAnimNode::draw(){

    if(isPlay){
        mainNode->removeAllChildren();
        CCArray* layers = (CCArray*)swfMotionData->getFrames()->objectAtIndex(playFrame);
        for(int i = 0; i < layers->count(); i++){
            SwfAnimMatrix* matrix = (SwfAnimMatrix*)layers->objectAtIndex(i);
            CCSprite* mc;
            if(mcs->objectForKey(matrix->getMcName().c_str())==NULL){
                CCLOG("SwfAnimNode::draw createSprite");
                createSprite(matrix);
            }else{
                mc = (CCSprite*)mcs->objectForKey(matrix->getMcName().c_str());
                if(matrix->getX() < 0 && matrix->getY() < 0){
                   mc->setAnchorPoint(ccp(matrix->getX()/matrix->getW()*-1, 1-matrix->getY()/matrix->getH()*-1));
                }
                CCAffineTransform affineTransform = __CCAffineTransformMake(matrix->getA(), -matrix->getB(),
                                                                            -matrix->getC(), matrix->getD(),
                                                                            matrix->getTx(),
                                                                            -matrix->getTy()+swfMotionData->getStageHeight()                                                                       );
                mc->setAdditionalTransform(affineTransform);
                
                if(mc->getChildrenCount() > 0){
                    for(int i=0; i < mc->getChildrenCount(); i++){
                        CCNodeRGBA* nodeRGBA = (CCNodeRGBA*)mc->getChildren()->objectAtIndex(i);
                        nodeRGBA->setOpacity(matrix->_colorTransform[3]*255);
                    }
                }
                mc->setOpacity(matrix->_colorTransform[3]*255);
                mc->setColor(ccc3(matrix->_colorTransform[0]*255, matrix->_colorTransform[1]*255, matrix->_colorTransform[2]*255));
                if(mc->getParent()==NULL){
                    mainNode->addChild(mc);
                }
                
            }
        }
    }
}

void SwfAnimNode::update(float dt){
    //CCLOG("SwfAnimNode::update");
    if(isPlay){
        //CCLOG("SwfAnimNode::update isPlay TRUE");
        currentFrame++;
        currentTotalSec += dt;
        playFrame = (int)floor(currentTotalSec/swfMotionData->getParSec() + 0.5f);
       // playFrame = (currentTotalSec/swfMotionData->getParSec());
        //CCLOG("SwfAnimNode::update %d %d", playFrame, swfMotionData->getTotalFrame());
        if(playFrame >= swfMotionData->getTotalFrame()){
            isPlay = isLoop;
            listener->OnSwfAnimSectionEnd(this->theId, this->motFile, this);
            playFrame = 0;
            currentFrame = 0;
            currentTotalSec = 0;
            swfMotionData->getLabelEnds()->removeAllObjects();
        }else{
            //ラベル
            CCString* label = (CCString*)swfMotionData->getLabels()->objectAtIndex(playFrame);
            //if(strlen(label->getCString()) > 0 && swfMotionData->getLabelEnds()->objectForKey(label->getCString())==NULL){
            //CCLOG("label %s", label->getCString());
            if(strlen(label->getCString()) > 0){
                swfMotionData->getLabelEnds()->setObject(label, label->getCString());
                listener->OnSwfAnimKeyframe(this->theId, this->motFile, this, label->getCString());
            }
        }
    }
}

void SwfAnimNode::play(const char* motFile, bool isLoop, float delay){
    this->unscheduleUpdate();
    this->scheduleUpdate();
    this->motFile = motFile;
    this->isTempLoop = isLoop;
    if(delay > 0){
        this->unschedule(schedule_selector(SwfAnimNode::load));
        this->scheduleOnce(schedule_selector(SwfAnimNode::load), delay);
    }else{
        load();
    }
}

void SwfAnimNode::play(bool isLoop, float delay){
    this->unscheduleUpdate();
    this->scheduleUpdate();
    this->isTempLoop = isLoop;
    if(delay > 0){
        this->unschedule(schedule_selector(SwfAnimNode::load));
        this->scheduleOnce(schedule_selector(SwfAnimNode::load), delay);
    }else{
        load();
    }
}

void SwfAnimNode::pause(){
    isPlay = false;
}

void SwfAnimNode::resume(){
    isPlay = true;
}

void SwfAnimNode::addSpriteDic(CCDictionary* spriteDic){
    this->spriteDic = spriteDic;
    if(spriteDic!=NULL)spriteDic->retain();
}

void SwfAnimNode::addFront(CCNode* node){
    frontNode->addChild(node);
}

void SwfAnimNode::addBack(CCNode* node){
    backNode->addChild(node);
}

void SwfAnimNode::load(){
    isLoop = isTempLoop;
    playFrame = 0;
    currentFrame = 0;
    currentTotalSec = 0;
    mainNode->removeAllChildren();
    isPlay = false;

    if(SwfMotionCache::getInstance()->datas->objectForKey(motFile)!=NULL){
        swfMotionData = (SwfMotionData*)SwfMotionCache::getInstance()->datas->objectForKey(motFile);

        this->setContentSize(CCSizeMake(swfMotionData->getStageWidth(), swfMotionData->getStageHeight()));
        this->setAnchorPoint(ccp(0.5, 0.5));

        frontNode->setPosition(ccp(swfMotionData->getStageWidth()/2, swfMotionData->getStageHeight()/2));
        backNode->setPosition(ccp(swfMotionData->getStageWidth()/2, swfMotionData->getStageHeight()/2));
        
        //mcs->removeAllObjects();
        
//        CCArray* layers = (CCArray*)swfMotionData->getFrames()->objectAtIndex(0);
//        for(int k = 0; k < layers->count(); k++){
//            SwfAnimMatrix* matrix = (SwfAnimMatrix*)layers->objectAtIndex(k);
//            createSprite(matrix);
//        }
        for(int i = 0; i < swfMotionData->getTotalFrame(); i++){
            CCArray* layers = (CCArray*)swfMotionData->getFrames()->objectAtIndex(i);
            for(int k = 0; k < layers->count(); k++){
                SwfAnimMatrix* matrix = (SwfAnimMatrix*)layers->objectAtIndex(k);
                if(mcs->objectForKey(matrix->getMcName().c_str())==NULL){
                    createSprite(matrix);
                }
            }
        }
        
        isPlay = true;
    }
}

void SwfAnimNode::createSprite(SwfAnimMatrix* matrix){
    CCSprite* mc = NULL;
    if(this->spriteDic != NULL && spriteDic->objectForKey(matrix->getMcName()) != NULL){
        //Spriteを指定
        CCLOG("SwfAnimNode::createSprite %s", matrix->getMcName().c_str());
        mc = (CCSprite*)spriteDic->objectForKey(matrix->getMcName());
    }else if(isUsePlist){
        //spriteSheetを使用、モーションデータ名のplistを使用(spriteSheet単体）
        string path = this->imgKey;
        if(path.length()>0){
            path.append("_");
        }
        path.append(matrix->getMcName());
        path.append(".png");
        //CCLOG("UseSpriteSheet %s", path.c_str());
        mc = CCSprite::createWithSpriteFrameName(path.c_str());
    }else{
        //個別画像、格納パスを指定
        string path = this->imgPath;
        path.append(matrix->getMcName());
        path.append(".png");
//        CCLOG("%s", this->imgPath.c_str());
//        CCLOG("imgPath %s", path.c_str());
        mc = CCSprite::create(path.c_str());
    }
    
    if(mc != NULL){
        mcs->setObject(mc, matrix->getMcName().c_str());
        CCAffineTransform affineTransform = __CCAffineTransformMake(matrix->getA(), -matrix->getB(),
                                                                -matrix->getC(), matrix->getD(),
                                                                matrix->getTx(),
                                                                -matrix->getTy()+swfMotionData->getStageHeight()
                                                                );
        mc->setAdditionalTransform(affineTransform);
        
        if(matrix->getBlendMode()=="add"){
            ccBlendFunc blend;
            blend.src = GL_SRC_ALPHA;
            blend.dst = GL_ONE;
            mc->setBlendFunc(blend);
        }else if(matrix->getBlendMode()=="subtract"){
            ccBlendFunc blend;
            blend.src = GL_ZERO;
            blend.dst = GL_ONE_MINUS_SRC_COLOR;
            mc->setBlendFunc(blend);
        }else{
            ccBlendFunc blend;
            blend.src = GL_SRC_ALPHA;
            blend.dst = GL_ONE_MINUS_SRC_ALPHA;
            mc->setBlendFunc(blend);
        }

        mainNode->addChild(mc);
    }
}

