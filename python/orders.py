import pandas as pd

orders = pd.DataFrame({
    "region": ["West", "East", "West", "East", "West", "East"],
    "units": [3, 5, 2, 4, 6, 3],
    "price": [18, 12, 25, 16, 14, 20],
    "returned": [False, False, True, False, False, True],
})

(
    orders
    .query("not returned")
    .assign(sales=lambda d: d.units * d.price)
    .pivot_table(index="region", values=["units", "sales"],
                 aggfunc="sum")
    .assign(avg_price=lambda d: (d.sales / d.units).round(2))
    .sort_values("sales", ascending=False)
)
