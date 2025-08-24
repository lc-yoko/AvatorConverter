#include "AppDelegate.h"
#include "HelloWorldScene.h"

USING_NS_CC;
using namespace std;

AppDelegate::AppDelegate() {

}

AppDelegate::~AppDelegate() 
{
}

bool AppDelegate::applicationDidFinishLaunching() {
    // initialize director
    CCDirector* pDirector = CCDirector::sharedDirector();
    CCEGLView* pEGLView = CCEGLView::sharedOpenGLView();
    
    pDirector->setOpenGLView(pEGLView);
	
    // EGLViewの枠のサイズを取得
    CCSize frame = pEGLView->getFrameSize();
    
    CCSize designSize = CCSizeMake(640, 960); //2:3
    
    float w = designSize.width;
    float h = w*(frame.height/frame.width);
    CCLOG("%f %f", w, h);
    pEGLView->setDesignResolutionSize(w, h, kResolutionShowAll);
    
    //メモリーストレージ起動
    float diffY = (h-designSize.height)/2;
    MemoryStorage::sharedMemoryStorage();
    memoryStorageSetFloat(MEM_KEY_DIFF_Y, diffY);
    
    // turn on display FPS
    pDirector->setDisplayStats(true);
    // set FPS. the default value is 1.0/60 if you don't call this
    pDirector->setAnimationInterval(1.0/60);

    pDirector->runWithScene(HelloWorld::scene());

    return true;
}

// This function will be called when the app is inactive. When comes a phone call,it's be invoked too
void AppDelegate::applicationDidEnterBackground() {
    CCDirector::sharedDirector()->stopAnimation();

    // if you use SimpleAudioEngine, it must be pause
    // SimpleAudioEngine::sharedEngine()->pauseBackgroundMusic();
}

// this function will be called when the app is active again
void AppDelegate::applicationWillEnterForeground() {
    CCDirector::sharedDirector()->startAnimation();

    // if you use SimpleAudioEngine, it must resume here
    // SimpleAudioEngine::sharedEngine()->resumeBackgroundMusic();
}
