#ifndef __Babel__CommandAnimNode__
#define __Babel__CommandAnimNode__

#include "SwfAnimNode.h"
#include "AppMacro.h"

class CommandAnimNode : public SwfAnimNode
{
public:
    static CommandAnimNode* create(const char* motFile, int theId, SwfAnimNodeListener *theListener);

protected:
    virtual void createSprite(SwfAnimMatrix* matrix);
};

#endif /* defined(__Babel__CommandAnimNode__) */
