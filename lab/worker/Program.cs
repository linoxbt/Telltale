// lab stand-in for a long-running .NET worker that holds job secrets in memory
using System; using System.Collections.Generic; using System.Security.Cryptography; using System.Threading;
var secrets = new Dictionary<string,string>(); var log = new List<string>();
string R(int n) => Convert.ToHexString(RandomNumberGenerator.GetBytes(n)).ToLower();
for (int i=0;i<3000;i++) secrets["JOB_SECRET_"+i] = "ghs_"+R(18);
int k=0; while(true){ log.Add("step "+(k++)+" "+R(24)); if(log.Count>2000) log.RemoveRange(0,500); Thread.Sleep(20); GC.KeepAlive(secrets); }
