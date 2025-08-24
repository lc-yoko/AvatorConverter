#include "CommandAnimNode.h"


CommandAnimNode* CommandAnimNode::create(const char* motFile, int theId, SwfAnimNodeListener *theListener){
    CommandAnimNode* commandAnimNode = new CommandAnimNode();
	if (commandAnimNode)
	{
        commandAnimNode->initialize(NULL, motFile, NULL, theId, theListener);
        commandAnimNode->autorelease();
		return commandAnimNode;
	}
	CC_SAFE_DELETE(commandAnimNode);
    return NULL;
}

void CommandAnimNode::createSprite(SwfAnimMatrix* matrix){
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
        string path = "";
        int commonloc = matrix->getMcName().find( "cmd_common_", 0 );
        int avaloc = matrix->getMcName().find( "ava", 0 );
        
        if(commonloc >= 0){
            path.append(STORAGE_PATH("command", "common"));
            path.append("/img/");
            path.append(matrix->getMcName());
            path.append(".png");
        }else if(avaloc >= 0){
            int loc = matrix->getMcName().find( "_", 0 );
            loc = matrix->getMcName().find( "_",loc+1 );
            string avaterMastCd = matrix->getMcName().substr(0, loc);
            CCLOG("avaterMastCd %s", avaterMastCd.c_str());
            path.append(STORAGE_PATH("avatar", avaterMastCd.c_str()));
            path.append("/img/");
            path.append(matrix->getMcName());
            path.append(".png");
        }else{
            CCLOG("img %s", matrix->getMcName().c_str());
            path.append(this->imgPath);
            path.append("img/");
            path.append(matrix->getMcName());
            path.append(".png");
        }
        mc = CCSprite::create(path.c_str());
    }
    
    if(mc != NULL){
        mcs->setObject(mc, matrix->getMcName().c_str());
        CCAffineTransform affineTransform = __CCAffineTransformMake(matrix->getA(), -matrix->getB(),
                                                                    -matrix->getC(), matrix->getD(),
                                                                    matrix->getTx(),
                                                                    -matrix->getTy()+getSwfMotionData()->getStageHeight()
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