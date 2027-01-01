#include <node_api.h>
#include <mach/mach.h>
#include <mach/mach_time.h>
#include <mach/thread_policy.h>
#include <math.h>
// Bound the reservation to this short-running worker. No process-wide settings.
static uint32_t ticks(double ms){
 mach_timebase_info_data_t tb;
 mach_timebase_info(&tb);
 return (uint32_t)(ms*1000000.*tb.denom/tb.numer);
}
static napi_value setMode(napi_env env,napi_callback_info info){
 size_t argc=1; napi_value arg,res; bool enable=false;
 napi_get_cb_info(env,info,&argc,&arg,NULL,NULL);
 if(argc)napi_get_value_bool(env,arg,&enable);
 thread_port_t t=mach_thread_self();
 kern_return_t err;
 if(enable){
  thread_time_constraint_policy_data_t p={ticks(1000./120.),ticks(.55),ticks(2.),TRUE};
  err=thread_policy_set(t,THREAD_TIME_CONSTRAINT_POLICY,(thread_policy_t)&p,THREAD_TIME_CONSTRAINT_POLICY_COUNT);
 }else{
  thread_standard_policy_data_t normal={0};
  err=thread_policy_set(t,THREAD_STANDARD_POLICY,(thread_policy_t)&normal,THREAD_STANDARD_POLICY_COUNT);
 }
 mach_port_deallocate(mach_task_self(),t);
 napi_create_int32(env,err,&res);
 return res;
}
static napi_value waitMs(napi_env env,napi_callback_info info){
 size_t n=1; napi_value a,r; double delay=0;
 napi_get_cb_info(env,info,&n,&a,NULL,NULL);
 if(n)napi_get_value_double(env,a,&delay);
 if(delay>0 && delay<100)mach_wait_until(mach_absolute_time()+ticks(delay));
 napi_get_undefined(env,&r);
 return r;
}
static napi_value init(napi_env env,napi_value exports){
 napi_value f;
 napi_create_function(env,"waitMs",NAPI_AUTO_LENGTH,waitMs,NULL,&f);
 napi_set_named_property(env,exports,"waitMs",f);
 napi_create_function(env,"setMode",NAPI_AUTO_LENGTH,setMode,NULL,&f);
 napi_set_named_property(env,exports,"setMode",f);
 return exports;
}
NAPI_MODULE(cadence42,init)
