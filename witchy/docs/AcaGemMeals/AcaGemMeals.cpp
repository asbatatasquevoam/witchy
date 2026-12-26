/*
 * Witchy soul gem meals. Local Skyrim SE Steam 1.7.104 + SKSE64 2.3.1.
 * The SKSE inventory extension provides a short-lived numeric key for each
 * supported row. The controller sends a request on E, gated by the quest.
 * The task only accesses the live player's inventory, on the game thread.
 * No menu object, entry or extra list borrowed from Scaleform is dereferenced later.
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
    SKSEPluginVersionData::kVersion, 1, "AcaGemMeals", "Acalypha", "",
    0,0,{RUNTIME_VERSION,0},PACKED_SKSE_VERSION
};
extern "C" __declspec(dllimport) void* __stdcall GetModuleHandleW(const wchar_t*);
extern "C" int _fltused = 0;
inline void* operator new(size_t,void* dst) noexcept { return dst; }
class TaskDelegate { public: virtual void Run()=0; virtual void Dispose()=0; };
namespace meal {
constexpr UInt32 GEM=52, PLAYER=62;
constexpr UInt32 forms[6][2]={{0x2e4e2,0x2e4e3},{0x2e4e4,0x2e4e5},{0x2e4e6,0x2e4f3},
                             {0x2e4f4,0x2e4fb},{0x2e4fc,0x2e4ff},{0x2e500,0x2e504}};
// Percent of each maximum. Index by shell, then by the actual soul size.
// The two Star artifacts, dummy and quest-only forms are excluded by design.
constexpr Byte nutrition[6][5]={
    {12,20,31,45,64}, {15,25,36,50,69}, {18,28,40,55,74},
    {22,32,44,62,80}, {26,36,48,68,85}, {30,40,54,75,100}
};
int tier(UInt32 id) {
    for(int i=0;i<6;++i) if(id==forms[i][0] || id==forms[i][1])return i;
    return -1;
}
UInt32 reward(UInt32 id,UInt32 soul){
    int row=tier(id);
    return (row<0 || soul==0 || soul>5) ? 0 : nutrition[row][soul-1];
}
// Views of SKSE 2.3.1 GameForms, GameObjects, GameReferences, GameExtraData,
// GameBSExtraData, GameTypes and ScaleformValue for exactly this game build.
struct Form { void** vt; Byte pad[12]; UInt32 id; Word aux; Byte type; Byte unused[5]; };
struct Gem { Form form; Byte pad[0xe8]; Byte soul,capacity; };
struct Extra { void** vt; Extra* next; union { UInt64 bits; void* payload; }; };
struct ExtraList { void* vt; Extra* head; Byte* present; UInt64 lock; };
template<class T> struct Node { T* item; Node* next; };
struct Entry { Form* form; Node<ExtraList>* lists; int count; };
struct Actor { Form form; Byte pad[0x50]; ExtraList extras; };
struct Changes { Node<Entry>* entries; Actor* owner; };
struct Value { void* api; UInt32 type,pad; union { double num; void* obj; }; };
struct Fixed { const char* data; };
struct Event { Fixed name,text; float number; Form* sender; };
struct Sink {
    virtual ~Sink() = default;
    virtual int Receive(Event*,void*)=0;
    static void operator delete(void*) noexcept {}
};
OFFSET(Form,id,0x14); OFFSET(Form,type,0x1a); OFFSET(Gem,soul,0x108);
OFFSET(Actor,extras,0x70); OFFSET(ExtraList,lock,0x18); OFFSET(Extra,payload,0x10);
OFFSET(Entry,count,0x10); OFFSET(Event,sender,0x18); OFFSET(Value,obj,0x10);
static_assert(sizeof(Entry)==0x18 && sizeof(Value)==0x18 && sizeof(ExtraList)==0x20);
struct API {
    Actor** player;
    UInt32 (*level)(Entry*);
    bool (*set)(void*,void*,const char*,Value*,bool);
    void (*read)(void*);
    void (*release)(void*);
    void (*add)(void*,Sink*);
    void (*send)(void*,Event*);
    Fixed* (*intern)(Fixed*,const char*);
};
static API api;
static SKSETaskInterface* tasks;
static SKSEMessagingInterface* messages;
static void* dispatcher;
static Fixed resultName,blank;
static UInt32 ready,epoch,busy;
bool equal(const char* a,const char* b) {
    if(!a || !b)return false;
    while(*a && *a==*b){++a;++b;}
    return *a==*b;
}
struct Guard {
    ExtraList* s;
    explicit Guard(ExtraList* x):s(x){api.read(&s->lock);}
    ~Guard(){api.release(&s->lock);}
};
UInt32 kind(Extra* x){return reinterpret_cast<UInt32(*)(Extra*)>(x->vt[1])(x);}
struct Stack { bool safe; UInt32 soul; UInt32 count; };
Stack inspect(ExtraList* x,UInt32 fallback) {
    Stack state{true,fallback,1};
    if(!x)return state;
    Guard guard(x);
    for(auto* e=x->head;e;e=e->next) {
        switch(kind(e)){
            case 0x88: case 0x95: state.safe=false; break; // alias / from-alias
            case 0x9c: state.soul=Byte(e->bits); break;   // ExtraSoul
            case 0x24: state.count=Word(e->bits); break;  // ExtraCount
        }
    }
    if(state.count==0 || state.count>32767)state.safe=false;
    return state;
}
Entry* find(Actor* p,UInt32 id) {
    Changes* c=nullptr;
    {Guard guard(&p->extras);
        for(Extra* e=p->extras.head;e;e=e->next)
            if(kind(e)==0x15){c=static_cast<Changes*>(e->payload);break;}
    }
    if(!c || c->owner!=p)return nullptr;
    for(auto* n=c->entries;n;n=n->next)
        if(n->item && n->item->form && n->item->form->type==GEM &&
           n->item->form->id==id && n->item->count>0)return n->item;
    return nullptr;
}
// A ticket never contains a usable Scaleform or inventory pointer. The opaque
// identity must match a freshly enumerated player stack before removal.
struct Ticket { UInt64 identity; UInt32 id,soul,stamp,token; };
constexpr UInt32 slots=1024;
static Ticket tickets[slots];
static UInt32 serial,gate;
bool acquire(){return !__atomic_exchange_n(&gate,1u,__ATOMIC_ACQUIRE);}
void unlock(){__atomic_store_n(&gate,0u,__ATOMIC_RELEASE);}
UInt32 issue(Entry* e) {
    if(!e || !e->form || e->form->type!=GEM || tier(e->form->id)<0 || e->count<=0)return 0;
    UInt32 soul=api.level(e);
    UInt32 amount=reward(e->form->id,soul);
    if(!amount)return 0;
    auto* gem=reinterpret_cast<Gem*>(e->form);
    UInt64 match=0;
    for(auto* n=e->lists;n;n=n->next) {
        if(!n->item)continue;
        Stack st=inspect(n->item,gem->soul);
        if(!st.safe)return 0;
        if(st.soul==soul){match=UInt64(n->item);break;}
    }
    if(!match && gem->soul!=soul)return 0;
    if(!acquire())return 0;
    if(++serial>131071)serial=1;
    UInt32 token=serial*128+amount; // <= 24 bits. Exact in a Papyrus float.
    tickets[serial%slots]={match,gem->form.id,soul,__atomic_load_n(&epoch,__ATOMIC_ACQUIRE),token};
    unlock();
    return token;
}
void extend(GFxMovieView*,GFxValue* object,InventoryEntryData* entry) {
    if(!__atomic_load_n(&ready,__ATOMIC_ACQUIRE) || !object || !entry)return;
    Value* obj=reinterpret_cast<Value*>(object);
    UInt32 kind=obj->type & 0x8f;
    if(!obj->api || !obj->obj || (kind!=6 && kind!=8))return;
    UInt32 token=issue(reinterpret_cast<Entry*>(entry));
    if(!token)return;
    Value value{nullptr,3,0,{double(token)}};
    api.set(obj->api,obj->obj,"acaMeal",&value,kind==8);
}
bool resolve(Entry* e,const Ticket& ticket,ExtraList*& target) {
    if(!e || !e->form || e->form->id!=ticket.id || e->count<1)return false;
    const UInt32 intrinsic=reinterpret_cast<Gem*>(e->form)->soul;
    UInt32 used=0;
    for(auto* n=e->lists;n;n=n->next){
        if(!n->item)continue;
        Stack st=inspect(n->item,intrinsic);
        if(!st.safe)return false;
        used+=st.count;
        if(ticket.identity && UInt64(n->item)==ticket.identity && st.soul==ticket.soul)
            target=n->item;
    }
    if(ticket.identity)return target!=nullptr;
    return used<UInt32(e->count) && intrinsic==ticket.soul;
}
// CommonLibSSE TESObjectREFR::RemoveItem slot 56. ObjectRefHandle is a
// nontrivial class returned through a hidden output pointer on MS x64.
struct ObjectHandle { UInt32 value; ObjectHandle():value(0){} ~ObjectHandle(){} };
using Remove=ObjectHandle(*)(Actor*,Form*,int,UInt32,ExtraList*,Actor*,void*,void*);
// Explicit MS x64 member ABI, with 'this' first and the result storage second.
using RemoveABI=ObjectHandle*(*)(Actor*,ObjectHandle*,Form*,int,UInt32,ExtraList*,Actor*,void*,void*);
bool consume(Actor* p,const Ticket& ticket) {
    if(!p || p->form.id!=0x14 || p->form.type!=PLAYER || !ticket.token ||
        ticket.stamp!=__atomic_load_n(&epoch,__ATOMIC_ACQUIRE) ||
        !reward(ticket.id,ticket.soul) || reward(ticket.id,ticket.soul)!=(ticket.token%128))return false;
    Entry* entry=find(p,ticket.id);
    ExtraList* target=nullptr;
    if(!resolve(entry,ticket,target))return false;
    int before=entry->count;
    auto remove=reinterpret_cast<RemoveABI>(p->form.vt[0x56]);
    if(!remove)return false;
    ObjectHandle handle;
    remove(p,&handle,entry->form,1,0,target,nullptr,nullptr,nullptr);
    // Entry and extra-list storage can disappear during the call.
    Entry* after=find(p,ticket.id);
    return (after?after->count:0)==before-1;
}
struct Task final:TaskDelegate {
    Ticket ticket;
    Form* gem; // a non-temporary base Skyrim.esm form
    void Run() override {
        auto* p=*api.player;
        if(consume(p,ticket)){
            Event result{resultName,blank,float(ticket.token%128),gem};
            api.send(dispatcher,&result);
        }
    }
    void Dispose() override {__atomic_store_n(&busy,0u,__ATOMIC_RELEASE);}
};
static constinit Task job{};
struct Receiver final:Sink {
    int Receive(Event* e,void*) override {
        if(!e || !equal(e->name.data,"AcaGemRequest") || !e->sender || e->sender->type!=GEM ||
           !(e->number>=128 && e->number<16777216))return 0;
        UInt32 token=UInt32(e->number);
        if(float(token)!=e->number || !acquire())return 0;
        Ticket t=tickets[(token/128)%slots];
        unlock();
        if(t.token!=token || t.id!=e->sender->id || t.stamp!=__atomic_load_n(&epoch,__ATOMIC_ACQUIRE) ||
           __atomic_exchange_n(&busy,1u,__ATOMIC_ACQ_REL))return 0;
        job.ticket=t;
        job.gem=e->sender;
        tasks->AddTask(&job);
        return 0;
    }
};
static void message(SKSEMessagingInterface::Message* m){
    using M=SKSEMessagingInterface;
    if(!m)return;
    if(m->type==M::kMessage_PreLoadGame || m->type==M::kMessage_NewGame)
        __atomic_add_fetch(&epoch,1u,__ATOMIC_ACQ_REL);
    if(m->type!=M::kMessage_DataLoaded || __atomic_load_n(&ready,__ATOMIC_ACQUIRE))return;
    dispatcher=messages->GetEventDispatcher(M::kDispatcher_ModEvent);
    if(!dispatcher)return;
    api.intern(&resultName,"AcaGemEaten");
    api.intern(&blank,"");
    if(!resultName.data)return;
    alignas(Receiver) static Byte storage[sizeof(Receiver)];
    api.add(dispatcher,new(storage) Receiver());
    __atomic_store_n(&ready,1u,__ATOMIC_RELEASE);
}
}
extern "C" __declspec(dllexport) bool SKSEPlugin_Load(const SKSEInterface* skse) {
    using namespace meal;
    if(!skse || skse->isEditor || skse->runtimeVersion!=RUNTIME_VERSION ||
       skse->skseVersion!=PACKED_SKSE_VERSION || !skse->QueryInterface || !skse->GetPluginHandle)return false;
    auto* sf=static_cast<SKSEScaleformInterface*>(skse->QueryInterface(kInterface_Scaleform));
    tasks=static_cast<SKSETaskInterface*>(skse->QueryInterface(kInterface_Task));
    messages=static_cast<SKSEMessagingInterface*>(skse->QueryInterface(kInterface_Messaging));
    if(!sf || sf->interfaceVersion<2 || !sf->RegisterForInventory ||
       !tasks || tasks->interfaceVersion<2 || !tasks->AddTask || !messages || messages->interfaceVersion<2 ||
       !messages->GetEventDispatcher || !messages->RegisterListener)return false;
    auto b=UInt64(GetModuleHandleW(nullptr));
    if(!b)return false;
    // Only the RVAs in the user's matching SKSE64 2.3.1 source are used.
    api.player=reinterpret_cast<Actor**>(b+0x03230778);           // GameAPI.cpp
    api.level=reinterpret_cast<decltype(api.level)>(b+0x00228B40); // GameExtraData.h
    api.set=reinterpret_cast<decltype(api.set)>(b+0x00CF8350);   // ScaleformValue.h
    api.read=reinterpret_cast<decltype(api.read)>(b+0x00CE3250); // GameTypes.h
    api.release=reinterpret_cast<decltype(api.release)>(b+0x00CE3510);
    api.add=reinterpret_cast<decltype(api.add)>(b+0x005EB480);   // GameEvents.h
    api.send=reinterpret_cast<decltype(api.send)>(b+0x001C81A0);
    api.intern=reinterpret_cast<decltype(api.intern)>(b+0x00EB0F90);
    if(!messages->RegisterListener(skse->GetPluginHandle(),"SKSE",message))return false;
    sf->RegisterForInventory(extend);
    return true;
}
