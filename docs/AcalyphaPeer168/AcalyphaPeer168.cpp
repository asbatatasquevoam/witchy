/*
 * AcalyphaPeer168, SKSE 2.3.1, Steam Skyrim 1.7.104 only.
 * A local viewer-side skin assignment for Hilda's private, zero-ID base.
 * Receives a live actor as a mod event sender. No raw NPC crosses the VM.
 * Uses the SKSE plugin API. No hooks, permanent IDs, equipment or save data.
 */
using UInt32 = unsigned int;
using UInt64 = unsigned long long;
using Byte = unsigned char;
using Word = unsigned short;
#define RUNTIME_VERSION RUNTIME_VERSION_1_7_104
#include "skse64/PluginAPI.h"
#include "skse64_common/skse_version.h"
static_assert(sizeof(void*)==8 && sizeof(SKSEPluginVersionData)==0x350);
static_assert(RUNTIME_VERSION==0x01070680 && PACKED_SKSE_VERSION==0x02030010);
#define OFFSET(t,f,n) static_assert(__builtin_offsetof(t,f)==n)

extern "C" __declspec(dllexport) constinit SKSEPluginVersionData SKSEPlugin_Version = {
    SKSEPluginVersionData::kVersion, 168, "AcalyphaPeer168", "Acalypha local adaptation", "",
    0,0,{RUNTIME_VERSION,0},PACKED_SKSE_VERSION
};
extern "C" __declspec(dllimport) void* __stdcall GetModuleHandleW(const wchar_t*);
extern "C" int _fltused = 0;
inline void* operator new(size_t,void* dst) noexcept { return dst; }

// SKSE GameThreads.h. These objects live in static storage for the DLL lifetime.
class TaskDelegate { public: virtual void Run()=0; virtual void Dispose()=0; };
namespace bridge {
// Small standard-layout views of the fields used from the exact-version SDK.
// GameForms.h, GameReferences.h, GameObjects.h, GameFormComponents.h, GameData.h.
enum : Byte { Armor=26, NPC=43, Character=62, ArmorAddon=102 };
struct Form { Byte unused[0x10]; UInt32 flags,id; Word aux; Byte type; Byte padding[5]; };
struct Actor { Form form; Byte prefix[0x20]; Form* base; Byte tail[0x20]; void* loaded; };
struct SkinForm { void* vtable; Form* skin; };
struct Npc { Form form; Byte prefix[0xe0]; SkinForm skinForm; };
template<typename T> struct Array { T* entries; UInt32 capacity,pad,count,pad2; };
struct ArmorRecord { Form form; Byte prefix[0x1e8]; Array<Form*> addons; };
struct File { Byte prefix[0x58]; char name[0x104]; Byte rest[0x31e]; Word lightIndex; };
struct Data { Byte prefix[0xd88]; Array<File*> light; };
OFFSET(Form,id,0x14); OFFSET(Form,type,0x1a);
OFFSET(Actor,base,0x40); OFFSET(Actor,loaded,0x68);
OFFSET(Npc,skinForm.skin,0x108); OFFSET(File,lightIndex,0x47a);
OFFSET(ArmorRecord,addons,0x208); OFFSET(Data,light,0xd88);
static_assert(sizeof(Array<File*>)==0x18);
// PapyrusEvents.h and GameEvents.h. SKSE delivers ModEvent callbacks synchronously.
struct FixedString { const char* data; };
struct Event { FixedString name,text; float number; Form* sender; };
OFFSET(Event,sender,0x18); static_assert(sizeof(Event)==0x20);
struct Sink {
    virtual ~Sink() = default;
    virtual int Receive(Event*,void*)=0;
    static void operator delete(void*) noexcept {} // Placement object, owned here.
};
struct Engine {
    Form* (*lookup)(UInt32);
    void (*addSink)(void*,Sink*);
    void (*dispatch)(void*,Event*);
    FixedString* (*makeString)(FixedString*,const char*);
    Data** data;
};
static Engine api;
static SKSETaskInterface* tasks;
static SKSEMessagingInterface* messages;
static void* dispatcher;
static FixedString resultName,emptyArg;
static UInt32 epoch;
static bool ready;

static bool equal(const char* a,const char* b){
    if(!a || !b) return false;
    for(;;++a,++b){
        auto x=*a,y=*b;
        if(x>='A' && x<='Z') x+=32;
        if(y>='A' && y<='Z') y+=32;
        if(x!=y) return false;
        if(!x) return true;
    }
}
static bool temporary(UInt32 id){return (id>>24)==0xff;}
static bool live(const Form* f){
    return f && f->type==Character && temporary(f->id) && !(f->flags & (0x20u|0x800u));
}
// Resolve only the nonplayable 08A4 from the viewer's own AcalyphaAppearance.esp.
// Reject any other light plugin, record type, or set of armor addons.
static Form* getSkin(UInt32 id){
    if((id & 0xFF000FFFu)!=0xFE0008A4u || !api.data || !*api.data) return nullptr;
    auto& files=(*api.data)->light;
    auto index=(id>>12)&0xfffu;
    if(!files.entries || files.count>4096 || files.count>files.capacity || index>=files.count) return nullptr;
    auto* file=files.entries[index];
    if(!file || file->lightIndex!=index || !equal(file->name,"AcalyphaAppearance.esp"))return nullptr;
    Form* record=api.lookup(id);
    if(!record || record->id!=id || record->type!=Armor || !(record->flags&4))return nullptr;
    auto& a=reinterpret_cast<ArmorRecord*>(record)->addons;
    if(!a.entries || a.count!=3 || a.capacity<3)return nullptr;
    UInt32 mask=0;
    for(UInt32 i=0;i<3;++i){
        auto* item=a.entries[i];
        if(!item || item->type!=ArmorAddon || item->id<id-3 || item->id>=id)return nullptr;
        mask|=1u<<(id-item->id);
    }
    return mask==14?record:nullptr;
}

enum Action : UInt32 { Apply, Manual, Verify };
struct Job final : TaskDelegate {
    UInt32 busy,refId,skinId,stamp;
    UInt64 actorIdentity,baseIdentity;
    Action mode;
    int process(Form* ref){
        if(!live(ref) || ref->id!=refId || UInt64(ref)!=actorIdentity)return -1;
        auto* actor=reinterpret_cast<Actor*>(ref);
        if(!actor->loaded || !actor->base || UInt64(actor->base)!=baseIdentity)return -2;
        Form* base=actor->base;
        if(base->type!=NPC)return -3;
        Form* local=api.lookup(0x14);
        if(!local || local==ref || local->id!=0x14 || local->type!=Character)return -4;
        auto* localBase=reinterpret_cast<Actor*>(local)->base;
        if(!localBase || localBase==base || localBase->id!=7 || localBase->type!=NPC)return -4;
        auto* desired=getSkin(skinId);
        if(!desired)return -5;
        // Same BGSSkinForm field as SKSE papyrusActorBase::SetSkin. No
        // registration, reassignment of form IDs, or edits to Player/race.
        auto& slot=reinterpret_cast<Npc*>(base)->skinForm.skin;
        if(slot==desired)return 2;
        if(mode==Verify)return -6;
        if(mode==Apply && slot && slot->id!=0xd64 && slot->id!=skinId-0x81)return -7;
        slot=desired;
        return reinterpret_cast<volatile Npc*>(base)->skinForm.skin==desired?1:-8;
    }
    void Run() override {
        if(stamp!=__atomic_load_n(&epoch,__ATOMIC_ACQUIRE))return;
        // Only dereference a fresh live form from the registry on the game
        // thread. The two opaque identity values are compared, never cast back.
        Form* ref=api.lookup(refId);
        if(!ref || UInt64(ref)!=actorIdentity || ref->type!=Character)return;
        int status=process(ref);
        Event reply{resultName,emptyArg,float(status),ref};
        api.dispatch(dispatcher,&reply);
    }
    void Dispose() override {__atomic_store_n(&busy,0u,__ATOMIC_RELEASE);}
};
static constinit Job job{};
struct Receiver final : Sink {
    int Receive(Event* e,void*) override {
        if(!e || !equal(e->name.data,"AcalyphaPeerRequest168") || !live(e->sender))return 0;
        Action action;
        if(equal(e->text.data,"Hilda.apply"))action=Apply;
        else if(equal(e->text.data,"Hilda.manual"))action=Manual;
        else if(equal(e->text.data,"Hilda.verify"))action=Verify;
        else return 0;
        // Papyrus passes only the lower 24 bits of an FE ID. This is lossless
        // in a float even for plugin slots above 0x7ff.
        if(!(e->number>=0 && e->number<=16777215))return 0;
        UInt32 low=UInt32(e->number);
        if(float(low)!=e->number || (low&4095)!=0x8a4)return 0;
        auto* a=reinterpret_cast<Actor*>(e->sender);
        if(!a->base || !a->loaded || __atomic_exchange_n(&job.busy,1u,__ATOMIC_ACQ_REL))return 0;
        job.refId=e->sender->id; job.skinId=0xfe000000u|low; job.mode=action;
        job.actorIdentity=UInt64(a); job.baseIdentity=UInt64(a->base);
        job.stamp=__atomic_load_n(&epoch,__ATOMIC_ACQUIRE);
        tasks->AddTask(&job);
        return 0;
    }
};
static void message(SKSEMessagingInterface::Message* m) {
    using M=SKSEMessagingInterface;
    if(!m)return;
    if(m->type==M::kMessage_PreLoadGame || m->type==M::kMessage_NewGame)
        __atomic_add_fetch(&epoch,1u,__ATOMIC_ACQ_REL);
    if(m->type!=M::kMessage_DataLoaded || ready)return;
    dispatcher=messages->GetEventDispatcher(M::kDispatcher_ModEvent);
    if(!dispatcher)return;
    api.makeString(&resultName,"AcalyphaPeerResult168");
    api.makeString(&emptyArg,"");
    if(!resultName.data)return;
    alignas(Receiver) static Byte storage[sizeof(Receiver)];
    auto* sink=new(storage) Receiver();
    ready=true;
    api.addSink(dispatcher,sink);
}
} // namespace bridge

extern "C" __declspec(dllexport) bool SKSEPlugin_Load(const SKSEInterface* skse) {
    using namespace bridge;
    if(!skse || skse->isEditor || skse->runtimeVersion!=RUNTIME_VERSION ||
       skse->skseVersion!=PACKED_SKSE_VERSION || !skse->QueryInterface || !skse->GetPluginHandle)return false;
    tasks=static_cast<SKSETaskInterface*>(skse->QueryInterface(kInterface_Task));
    messages=static_cast<SKSEMessagingInterface*>(skse->QueryInterface(kInterface_Messaging));
    if(!tasks || tasks->interfaceVersion<2 || !tasks->AddTask || !messages || messages->interfaceVersion<2 ||
       !messages->GetEventDispatcher || !messages->RegisterListener)return false;
    auto module=UInt64(GetModuleHandleW(nullptr));
    if(!module)return false;
    // Official SKSE 2.3.1 SDK, exact runtime. GameForms.cpp, GameEvents.h,
    // GameTypes.h StringCache::Ref and GameData.cpp respectively.
    api.lookup=reinterpret_cast<decltype(api.lookup)>(module+0x001E5860);
    api.addSink=reinterpret_cast<decltype(api.addSink)>(module+0x005EB480);
    api.dispatch=reinterpret_cast<decltype(api.dispatch)>(module+0x001C81A0);
    api.makeString=reinterpret_cast<decltype(api.makeString)>(module+0x00EB0F90);
    api.data=reinterpret_cast<Data**>(module+0x0219DED8);
    return messages->RegisterListener(skse->GetPluginHandle(),"SKSE",message);
}
