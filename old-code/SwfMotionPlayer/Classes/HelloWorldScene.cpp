#include "HelloWorldScene.h"

USING_NS_CC;

CCScene* HelloWorld::scene()
{
    CCScene *scene = CCScene::create();
    HelloWorld *layer = HelloWorld::create();
    scene->addChild(layer);
    return scene;
}

bool HelloWorld::init()
{
    if ( !CCLayer::init() )
    {
        return false;
    }
    
    string commandName = AnimConst::COMMAND_NAME;
    string commandPath = commandName;
    commandPath.append("/");
    commandPath.append(commandName);
    commandPath.append(".mot");
    string path = STORAGE_PATH("command", commandPath.c_str());
    CommandAnimNode* commandNode = CommandAnimNode::create(path.c_str(), 0, this);
    addChild(commandNode);
    commandNode->setPosition(ccpFix(320, 564));
    commandNode->play(true);
    

    CCSprite* bgSprite = CCSprite::create("storage/guild_bg.png");
    addChild(bgSprite);
    bgSprite->setPosition(CCP_CENTER);
    
    return true;
}

void HelloWorld::OnSwfAnimSectionEnd(int theId, std::string theLabelName, CCNode* node){
//    if(theId==0){
//        node->removeFromParentAndCleanup(true);
//    }
}

void HelloWorld::menuCloseCallback(CCObject* pSender){
    
}