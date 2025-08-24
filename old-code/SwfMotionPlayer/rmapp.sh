#!/bin/bash

if [ $# -ne 1 ]; then
  echo "Usage: ./$0 projectname"
  exit 1
fi

for path in ~/Library/Developer/Xcode/DerivedData/$1-*/Build/Products/*
do
  if test -e "${path}/$1.app" ; then
    echo "rm -rf \"${path}/$1.app\""
    rm -rf "${path}/$1.app"
  fi
done

exit 0
