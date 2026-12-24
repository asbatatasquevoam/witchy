Scriptname GlobalVariable extends Form native

float Function GetValue() native
Function SetValue(float afNewValue) native
int Function GetValueInt()
    return GetValue() as int
EndFunction
Function SetValueInt(int aiNewValue)
    SetValue(aiNewValue as float)
EndFunction
