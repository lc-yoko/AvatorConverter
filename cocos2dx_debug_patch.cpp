// SwfAnimNode.cpp のデバッグパッチ
// draw() メソッドに追加するコード

void SwfAnimNode::draw(){
    if(isPlay){
        mainNode->removeAllChildren();
        CCArray* layers = (CCArray*)swfMotionData->getFrames()->objectAtIndex(playFrame);
        
        // === デバッグ出力追加 ===
        CCLOG("=== Frame %d Debug ===", playFrame);
        CCLOG("SwfAnimNode position: (%.1f, %.1f)", this->getPositionX(), this->getPositionY());
        CCLOG("mainNode position: (%.1f, %.1f)", mainNode->getPositionX(), mainNode->getPositionY());
        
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
                
                CCAffineTransform affineTransform = __CCAffineTransformMake(
                    matrix->getA(), -matrix->getB(),
                    -matrix->getC(), matrix->getD(),
                    matrix->getTx(),
                    -matrix->getTy()+swfMotionData->getStageHeight()
                );
                mc->setAdditionalTransform(affineTransform);
                
                // === 重要：実際の最終座標をログ出力 ===
                CCPoint finalPos = mc->getPosition();
                CCPoint worldPos = mc->convertToWorldSpace(CCPointZero);
                
                CCLOG("Sprite %s:", matrix->getMcName().c_str());
                CCLOG("  Matrix: tx=%.1f, ty=%.1f", matrix->getTx(), matrix->getTy());
                CCLOG("  Affine: tx=%.1f, ty=%.1f", matrix->getTx(), -matrix->getTy()+swfMotionData->getStageHeight());
                CCLOG("  Final pos: (%.1f, %.1f)", finalPos.x, finalPos.y);
                CCLOG("  World pos: (%.1f, %.1f)", worldPos.x, worldPos.y);
                
                if(mc->getParent()==NULL){
                    mainNode->addChild(mc);
                }
            }
        }
        
        CCLOG("=== End Frame %d ===", playFrame);
    }
}