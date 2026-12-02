import matplotlib.pyplot as plt
import pandas as pd

daily = pd.Series([12, 15, 13, 21, 17, 25, 19],
                  index=range(1, 8), name="Orders")
average = daily.rolling(3).mean()
print(pd.concat(
    [daily, average.rename("3-day mean")],
    axis=1,
))

fig, ax = plt.subplots()
ax.bar(daily.index, daily, color="silver")
ax.plot(average, color="maroon", marker="o")
ax.set(xlabel="Day", ylabel="Orders", xticks=daily.index)
