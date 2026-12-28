// Reelz: stereo tape machine effect, dual mono as its reference. Input -> tape path: wow and flutter delay
// (plus hiss) -> bass, deck midrange and bias EQ -> compression -> soft saturation -> deck bandwidth.
// Enhance runs beside the tape path: a sweetened copy of the input (lifted top, its own slow-attack
// compressor) added to it. Calibration voices both; Deck, Bias and Headroom voice the tape path only.
// Deck "Bypass" leaves the tape out (electronics colour only). Then Width -> Mix -> Level.
// MIT, GreasyCratez. Parameter order and factory sounds come from tools/panel.py.
#include "gp_bank.h"
#include "gc_preset_report.h"
#include <atomic>
#include <cmath>
using namespace gp;

class Reelz : public mpc::Plugin {
    static constexpr int kLine = 4096;                 // wow + flutter travel: under 8 ms even at 192 kHz
    struct Track { float bass=0, mid=0, last=0, top=0, env=0, glue=0; float line[kLine]{}; } track[2];
    struct Mix { float level, mix, drive, bias, enhance, width, bass, body, air, keep, high, squeeze, makeup, wow, flutter, hiss; } mix{};
    float rate=44100, wowPhase=0, flutterPhase=0;
    int write=0;
    unsigned noise=0x6e624eb7u;
    bool fresh=true;
    std::atomic<bool> clear{true};
    static float db(float v){ return std::pow(10.f,v*.05f); }
    static float soft(float x){
        x=mpc::clamp(x,-3.f,3.f);
        return x*(27+x*x)/(27+9*x*x);
    }
    static float flush(float x){ return std::abs(x)<1e-18f?0:x; }
    static float wave(float phase){                    // cheap sine, phase 0..1
        const float t=2*phase-1, y=4*t*(1-std::abs(t));
        return y*(.775f+.225f*std::abs(y));
    }
    static mpc::PluginInfo identity(){
        mpc::PluginInfo p;
        p.name="Reelz"; p.vendor="GreasyCratez"; p.version=3000;
        p.uniqueId=MPC_FOURCC('G','c','3','p');
        p.numInputs=2; p.numOutputs=2; p.isInstrument=false;
        return p;
    }
public:
    Reelz():mpc::Plugin(identity()){
        std::vector<float> defaults;
        for(int i=0;i<Count;i++){
            auto p=descriptor(i);
            addParam(p); defaults.push_back(p.def);
        }
        for(const auto& b:factoryBank){
            auto p=defaults;
            for(int i=0;i<b.count;i++) p[b.values[i].id]=b.values[i].value;
            addProgram(b.name,p);
        }
    }
    bool formatValue(int i,float v,std::string& out) override {
        if(i<0 || i>=Count || !*unitOf[i]) return false;
        out=param(i).display(v)+" "+unitOf[i]; return true;
    }
    void prepare(double sr,int) override { rate=mpc::clamp(float(sr),16000.f,192000.f); reset(); }
    void reset() override { clear.store(true); }
    void process(mpc::ProcessContext& ctx) override {
        if(ctx.numOutputs<1) return;
        if(clear.exchange(false)){
            for(auto& t:track) t=Track{};
            wowPhase=flutterPhase=0; write=0; fresh=true;
        }
        const int d=getInt(kdeck), c=getInt(kcal);
        // Deck: Master, Studio, Cassette, Bypass. Calibration: Open (most open) to Crush (most compressed).
        const float cutoff[]={17500,11000,5200,20000}, deckSqueeze[]={.6f,1,1.7f,0}, body[]={0,.30f,.14f,0};
        const float push[]={.8f,1.15f,1.5f,2.4f}, squeeze[]={.1f,.35f,.9f,2.7f};
        const float topTrim[]={1,1,.85f,.6f}, air[]={.08f,.18f,-.08f,-.14f}, keep[]={0,0,.75f,0};
        const bool tapeOn=d<3;
        const float bias=tapeOn?get(kbias)*.01f:0;          // + is brightest, - darkest and denser
        const float drive=db(get(kdrive)+(tapeOn?6*(1-getInt(khead)):0))*(tapeOn?push[c]*(1+.24f*d):.6f);
        auto pole=[&](float hz){return 1-std::exp(-6.2831853f*std::min(hz,.45f*rate)/rate);};
        const float w=tapeOn?get(kwow)*.01f:0, f=tapeOn?get(kflutter)*.01f:0, h=tapeOn?get(khiss)*.01f:0;
        Mix target{db(get(klevel)),get(kmix)*.01f,drive,bias,get(kenhance)*.01f,get(kwidth)*.01f,
            tapeOn?.07f+.11f*d+(c==2?.28f:0)-.12f*bias:0,body[d],tapeOn?air[c]:0,keep[c],
            pole(tapeOn?cutoff[d]*topTrim[c]*std::exp2(.8f*bias):cutoff[d]),
            squeeze[c]*deckSqueeze[d]*(1-.35f*bias),std::pow(drive,-.85f),
            w*w*.0030f*rate*(1+.35f*d),f*f*.00022f*rate*(1+.35f*d),h*h*.006f*(1+d)};
        // Make up for what the compressor takes, so a calibration changes density more than level.
        target.makeup*=(1+.2f*drive*target.squeeze)/(1+.07f*drive);
        if(fresh){mix=target; fresh=false;}
        const float fast=pole(c==1?12:c==3?700:115), slow=pole(2), lazy=pole(16), low=pole(160), mid=pole(2350), glide=pole(30);
        const float wowStep=.55f/rate, flutterStep=8.3f/rate;
        for(int i=0;i<ctx.numFrames;i++){
            auto smooth=[&](float& x,float y){x+=glide*(y-x);};
            smooth(mix.level,target.level); smooth(mix.mix,target.mix); smooth(mix.drive,target.drive);
            smooth(mix.bias,target.bias); smooth(mix.enhance,target.enhance); smooth(mix.width,target.width);
            smooth(mix.bass,target.bass); smooth(mix.high,target.high); smooth(mix.squeeze,target.squeeze);
            smooth(mix.makeup,target.makeup); smooth(mix.wow,target.wow); smooth(mix.flutter,target.flutter);
            smooth(mix.hiss,target.hiss); smooth(mix.body,target.body); smooth(mix.air,target.air);
            smooth(mix.keep,target.keep);
            wowPhase+=wowStep; if(wowPhase>=1) wowPhase-=1;
            flutterPhase+=flutterStep; if(flutterPhase>=1) flutterPhase-=1;
            const float delay=mpc::clamp(mix.wow*(1+wave(wowPhase))+mix.flutter*(1+wave(flutterPhase)),0.f,float(kLine-2));
            const int whole=int(delay);
            const float frac=delay-whole;
            float dry[2], in[2];
            for(int ch=0;ch<2;ch++){
                float x=ch<ctx.numInputs?ctx.inputs[ch][i]:(ctx.numInputs?ctx.inputs[0][i]:0.f);
                if(!(x>-8 && x<8)) x=0;
                dry[ch]=x;
                Track& z=track[ch];
                z.line[write]=x;
                const int at=(write-whole)&(kLine-1);
                const float a=z.line[at], b=z.line[(at-1)&(kLine-1)];
                noise^=noise<<13; noise^=noise>>17; noise^=noise<<5;
                in[ch]=a+frac*(b-a)+mix.hiss*(int(noise)*4.6566e-10f);
            }
            write=(write+1)&(kLine-1);
            float wet[2];
            const float enh=.8f*mix.enhance, blend=1/(1+.55f*enh);
            for(int ch=0;ch<2;ch++){
                Track& z=track[ch];
                const float x=in[ch];
                z.bass=flush(z.bass+low*(x-z.bass)); z.mid=flush(z.mid+mid*(x-z.mid));
                const float air=x-z.mid;
                // MX (Thick) lets the bass past its compressor.
                const float peak=std::abs(x-mix.keep*z.bass);
                z.env=flush(z.env+(peak>z.env?fast:slow)*(peak-z.env));
                const float gain=mix.drive/(1+mix.squeeze*z.env*mix.drive);
                const float u=(x+mix.bass*z.bass+mix.body*(z.mid-z.bass)+(.72f*mix.bias+mix.air)*air)*gain;
                // Interpolated midpoint and full sample through the same curve.
                const float tape=.5f*(soft(.5f*(u+z.last))+soft(u))*mix.makeup;
                z.last=flush(u);
                z.top=flush(z.top+mix.high*(tape-z.top));
                // Enhance: beside the tape, from the clean input. The slow attack lets transients through.
                const float hit=std::abs(dry[ch]);
                z.glue=flush(z.glue+(hit>z.glue?lazy:slow)*(hit-z.glue));
                const float sweet=1.3f*soft((dry[ch]+(.55f+mix.air)*air)/(1+1.5f*z.glue));
                wet[ch]=(z.top+enh*sweet)*blend;
            }
            const float m=.5f*(wet[0]+wet[1]), side=.5f*(wet[0]-wet[1])*mix.width;
            wet[0]=m+side; wet[1]=m-side;
            for(int ch=0;ch<2 && ch<ctx.numOutputs;ch++)
                ctx.outputs[ch][i]=mix.level*(dry[ch]+mix.mix*(soft(wet[ch])-dry[ch]));
        }
    }
};
GC_PLUGIN_ENTRY(Reelz)
