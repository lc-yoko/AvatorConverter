#ifndef __ByteReader__
#define __ByteReader__

#include <string>
using namespace std;

class ByteReader
{
public:
	ByteReader(unsigned char *data, int size);
    unsigned char readByte();
	bool readBool();
    short readShort();
    int readInt();
	string readString();
	float readFloat();
  
private:
    unsigned char *buffer;
	int size;
	int position;
};
#endif /* defined(__ByteReader__) */
