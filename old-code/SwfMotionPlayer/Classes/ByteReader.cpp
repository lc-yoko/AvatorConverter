#include "ByteReader.h"

ByteReader::ByteReader(unsigned char *data, int size){
	buffer = data;
	this->size = size;
	position = 0;
}

unsigned char ByteReader::readByte(){
	unsigned char x = buffer[position];
	++position;
	return x;
}

int ByteReader::readInt(){
	return (int) (readByte())
    | (int) (readByte() << 8)
    | (int) (readByte() << 16)
    | (int) (readByte() << 24);
}

short ByteReader::readShort(){
	return readByte() | (readByte() << 8);
}

string ByteReader::readString(){
    std::string aString;
    int aLen = readShort();
    for (int i = 0; i < aLen; i++){
        aString += (char) readByte();
    }
    return aString;
}

float ByteReader::readFloat(){
    unsigned char bytes[4];
    for(int i=0;i < 4;++i){
        bytes[i]=(unsigned int)readByte();
    }
	return *(float*)bytes;
}

bool ByteReader::readBool()
{
	return (readByte()!=0x00);
}
