// Written by tools/bank.py: do not edit.
#pragma once
#include "gp_params.h"
namespace gp {
struct BankValue { int id; float value; };
struct BankProgram { const char* name; int count; BankValue values[9]; };
static const BankProgram factoryBank[] = {
    {"Mixdown", 0, {}},
    {"Master Glue", 7, {{kdeck, 0}, {kcal, 0}, {kdrive, 4}, {khead, 2}, {kbias, 40}, {kenhance, 0}, {klevel, 1}}},
    {"Drum Punch", 7, {{kdeck, 1}, {kcal, 2}, {kdrive, 10}, {khead, 2}, {kbias, 40}, {kenhance, 27}, {klevel, -2}}},
    {"Thick Bottom", 6, {{kdeck, 1}, {kcal, 2}, {kdrive, 9}, {kbias, -15}, {kwidth, 80}, {klevel, -1.5f}}},
    {"Crushed Break", 6, {{kdeck, 2}, {kcal, 3}, {kdrive, 16}, {khead, 1}, {kenhance, 9}, {klevel, 3.5f}}},
    {"Dusty Cassette", 9, {{kdeck, 2}, {kcal, 2}, {kdrive, 10}, {kwow, 38}, {kflutter, 28}, {khiss, 30}, {kbias, -26}, {kenhance, 5}, {klevel, -3}}},
    {"Warped Keys", 7, {{kdeck, 2}, {kcal, 0}, {kdrive, 4}, {kwow, 70}, {kflutter, 35}, {khiss, 12}, {kwidth, 120}}},
    {"Parallel Smash", 6, {{kdeck, 0}, {kcal, 3}, {kdrive, 20}, {khead, 0}, {kmix, 40}, {klevel, 2}}},
};
}
