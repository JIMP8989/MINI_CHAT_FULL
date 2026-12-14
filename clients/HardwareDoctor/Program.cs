using System.Runtime.InteropServices;
using System.Text.Json;
var info=GC.GetGCMemoryInfo();
Console.WriteLine(JsonSerializer.Serialize(new {
 os=RuntimeInformation.OSDescription, architecture=RuntimeInformation.OSArchitecture.ToString(),
 logicalCores=Environment.ProcessorCount, gcAvailableBytes=info.TotalAvailableMemoryBytes,
 process64bit=Environment.Is64BitProcess, note="GC budget is not measured free physical RAM or VRAM."
},new JsonSerializerOptions{WriteIndented=true}));