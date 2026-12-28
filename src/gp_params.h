// Written by tools/panel.py: do not edit. The order and the ids are permanent once released.
#pragma once
#include "mpc_plugin.h"
namespace gp {
enum Param { klevel, kwow, kflutter, khiss, kmix, kdeck, kcal, kdrive, khead, kbias, kenhance, kwidth, Count };
constexpr int kSound = 12;                 // parameters from here on only show things
inline mpc::Param descriptor(int i) {
    mpc::Param p;
    switch (i) {
    case 0: p = mpc::floatParam("level","Level",-24,12,0,"",1); break;
    case 1: p = mpc::floatParam("wow","Wow",0,100,0,"",0); break;
    case 2: p = mpc::floatParam("flutter","Flutter",0,100,0,"",0); break;
    case 3: p = mpc::floatParam("hiss","Hiss",0,100,0,"",0); break;
    case 4: p = mpc::floatParam("mix","Mix",0,100,100,"",0); break;
    case 5: p = mpc::choiceParam("deck","Deck",{"Master","Studio","Cassette","Bypass"},1); break;
    case 6: p = mpc::choiceParam("cal","Calibration",{"Open","Punch","Thick","Crush"},1); break;
    case 7: p = mpc::floatParam("drive","Drive",-12,24,6,"",1); break;
    case 8: p = mpc::choiceParam("head","Headroom",{"Low","Pro","High"},1); break;
    case 9: p = mpc::floatParam("bias","Bias",-100,100,0,"",0); break;
    case 10: p = mpc::floatParam("enhance","Enhance",0,100,20,"",0); break;
    case 11: p = mpc::floatParam("width","Width",0,200,100,"",0); break;
    default: break;
    }
    return p;
}
constexpr const char* unitOf[] = {"dB","%","%","%","%","","","dB","","%","%","%"};
constexpr bool hiddenAt[] = {true,false,false,false,false,false,false,false,false,false,false,false};
}
