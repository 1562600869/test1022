from datetime import date, datetime

from storage import load, save


def add_ingredient(name, unit, stock, cost_per_unit):
    data = load()
    if name in data["ingredients"]:
        print(f"原料「{name}」已存在，当前库存 {data['ingredients'][name]['stock']} {unit}")
        return
    data["ingredients"][name] = {
        "unit": unit,
        "stock": stock,
        "cost_per_unit": cost_per_unit,
    }
    save(data)
    print(f"已添加原料「{name}」：库存 {stock} {unit}，成本 {cost_per_unit} 分/{unit}")


def add_recipe(name, price, ingredients_str):
    data = load()
    parts = [p.strip() for p in ingredients_str.split(",") if p.strip()]
    recipe_ingredients = {}
    missing = []
    invalid_qty = []
    for part in parts:
        try:
            ing_name, qty_str = part.rsplit(":", 1)
        except ValueError:
            invalid_qty.append(f"{part}（格式错误，应为 原料名:克数）")
            continue
        ing_name = ing_name.strip()
        qty_str = qty_str.strip()
        try:
            qty = int(qty_str)
        except ValueError:
            invalid_qty.append(f"{ing_name}:{qty_str}（用量必须是整数）")
            continue
        if qty <= 0:
            invalid_qty.append(f"{ing_name}:{qty}（用量必须是正整数）")
            continue
        if ing_name not in data["ingredients"]:
            missing.append(ing_name)
        recipe_ingredients[ing_name] = qty

    if invalid_qty:
        print("配方用量格式有误：")
        for s in invalid_qty:
            print(f"  - {s}")
        return

    if missing:
        print(f"以下原料尚未登记：{', '.join(missing)}，请先 add-ingredient")
        return

    data["recipes"][name] = {
        "price": price,
        "ingredients": recipe_ingredients,
    }
    save(data)
    detail = "、".join(f"{k}:{v}克" for k, v in recipe_ingredients.items())
    print(f"已添加配方「{name}」：单价 {price} 分，配方 [{detail}]")


def sell(recipe_name, qty):
    data = load()
    if recipe_name not in data["recipes"]:
        print(f"配方「{recipe_name}」不存在")
        return

    recipe = data["recipes"][recipe_name]
    insufficient = []
    for ing_name, need_qty in recipe["ingredients"].items():
        total_need = need_qty * qty
        ing = data["ingredients"].get(ing_name)
        if not ing or ing["stock"] < total_need:
            have = ing["stock"] if ing else 0
            insufficient.append(f"{ing_name}(需{total_need}，有{have})")

    if insufficient:
        print(f"库存不足，无法售出 {recipe_name} × {qty}，以下原料缺少：")
        for s in insufficient:
            print(f"  - {s}")
        return

    for ing_name, need_qty in recipe["ingredients"].items():
        data["ingredients"][ing_name]["stock"] -= need_qty * qty

    data["sales"].append({
        "recipe": recipe_name,
        "qty": qty,
        "date": date.today().isoformat(),
        "price": recipe["price"],
    })
    save(data)
    total_price = recipe["price"] * qty
    print(f"已售出 {recipe_name} × {qty}，收入 {total_price} 分")


def daily_profit(target_date):
    try:
        datetime.strptime(target_date, "%Y-%m-%d")
    except ValueError:
        print(f"日期格式不合法：{target_date}，正确格式应为 YYYY-MM-DD，例如 2024-03-20")
        return
    data = load()
    revenue = 0
    cost = 0
    sales_list = []

    for sale in data["sales"]:
        if sale["date"] != target_date:
            continue
        recipe = data["recipes"].get(sale["recipe"])
        if not recipe:
            continue
        sale_revenue = sale["price"] * sale["qty"]
        revenue += sale_revenue
        sale_cost = 0
        for ing_name, need_qty in recipe["ingredients"].items():
            ing = data["ingredients"].get(ing_name)
            if ing:
                sale_cost += ing["cost_per_unit"] * need_qty * sale["qty"]
        cost += sale_cost
        sales_list.append((sale["recipe"], sale["qty"], sale_revenue))

    profit = revenue - cost

    if not sales_list:
        print(f"{target_date} 无销售记录")
        return

    print(f"=== {target_date} 日报 ===")
    for name, qty, rev in sales_list:
        print(f"  {name} × {qty}  收入 {rev} 分")
    print(f"──────────────────────")
    print(f"销售额：{revenue} 分（{revenue / 100:.2f} 元）")
    print(f"原料成本：{cost} 分（{cost / 100:.2f} 元）")
    print(f"毛利：{profit} 分（{profit / 100:.2f} 元）")
    if revenue > 0:
        print(f"毛利率：{profit / revenue * 100:.1f}%")


def low_stock(threshold):
    data = load()
    result = []
    for name, ing in data["ingredients"].items():
        if ing["stock"] < threshold:
            result.append((name, ing["stock"], ing["unit"]))

    if not result:
        print(f"所有原料库存均 ≥ {threshold}")
        return

    print(f"=== 库存不足 {threshold} 的原料 ===")
    for name, stock, unit in sorted(result, key=lambda x: x[1]):
        print(f"  {name}：{stock} {unit}")
