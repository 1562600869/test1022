import argparse
import sys

from shop import add_ingredient, add_recipe, sell, daily_profit, low_stock


def main():
    parser = argparse.ArgumentParser(description="奶茶外卖档口管理工具")
    sub = parser.add_subparsers(dest="command")

    p_ing = sub.add_parser("add-ingredient", help="添加原料")
    p_ing.add_argument("name", help="原料名称")
    p_ing.add_argument("--unit", required=True, help="单位，如 克/毫升")
    p_ing.add_argument("--stock", required=True, type=int, help="初始库存量")
    p_ing.add_argument("--cost-per-unit", required=True, type=int, help="每单位成本（整数分）")

    p_rec = sub.add_parser("add-recipe", help="添加配方")
    p_rec.add_argument("name", help="配方名称")
    p_rec.add_argument("--price", required=True, type=int, help="单价（整数分）")
    p_rec.add_argument("--ingredients", required=True, help="配方，格式：原料名:克数,...")

    p_sell = sub.add_parser("sell", help="记录售出")
    p_sell.add_argument("recipe", help="配方名称")
    p_sell.add_argument("--qty", required=True, type=int, help="售出数量")

    p_profit = sub.add_parser("daily-profit", help="查看某日毛利")
    p_profit.add_argument("--date", required=True, help="日期，如 2024-03-20")

    p_low = sub.add_parser("low-stock", help="库存不足的原料")
    p_low.add_argument("--threshold", required=True, type=int, help="阈值")

    args = parser.parse_args()

    if args.command == "add-ingredient":
        add_ingredient(args.name, args.unit, args.stock, args.cost_per_unit)
    elif args.command == "add-recipe":
        add_recipe(args.name, args.price, args.ingredients)
    elif args.command == "sell":
        sell(args.recipe, args.qty)
    elif args.command == "daily-profit":
        daily_profit(args.date)
    elif args.command == "low-stock":
        low_stock(args.threshold)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
