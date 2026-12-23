name = "设备A"
temperature = 65
limit = 80

print("设备名称", name)
print("当前温度", temperature)

if temperature > limit:
    print("温度异常")
else:
    print("温度正常")

temperature = 90

if temperature > limit:
    print("需要创建工单")