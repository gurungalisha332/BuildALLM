from decimal import ROUND_FLOOR, ROUND_HALF_UP, Decimal


def main():
    purchased = 1247
    purchase_price = Decimal("38.75")
    sell_rate = Decimal("0.83")
    list_price = Decimal("64.90")
    discount_rate = Decimal("0.12")
    return_rate = Decimal("0.07")
    resale_price = Decimal("21.40")
    shipping_price = Decimal("2.85")
    fixed_costs = Decimal("6730")

    sold = int((purchased * sell_rate).to_integral_value(rounding=ROUND_FLOOR))
    returned = int((sold * return_rate).to_integral_value(rounding=ROUND_FLOOR))
    net_sold = sold - returned
    unsold = purchased - sold
    discounted_price = list_price * (1 - discount_rate)
    gross_sales = sold * discounted_price
    refunds = returned * discounted_price
    net_sales = gross_sales - refunds
    resale_revenue = unsold * resale_price
    total_revenue = net_sales + resale_revenue
    purchase_costs = purchased * purchase_price
    shipping_costs = purchased * shipping_price
    total_costs = purchase_costs + shipping_costs + fixed_costs
    profit = total_revenue - total_costs
    final_profit = profit.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    print(f"Units purchased: {purchased}")
    print(f"Units sold: {sold}")
    print(f"Units returned: {returned}")
    print(f"Net units sold: {net_sold}")
    print(f"Unsold units: {unsold}")
    amounts = {
        "Discounted price": discounted_price,
        "Gross regular sales": gross_sales,
        "Refunds": refunds,
        "Net regular sales": net_sales,
        "Resale revenue": resale_revenue,
        "Total revenue": total_revenue,
        "Purchase costs": purchase_costs,
        "Shipping costs": shipping_costs,
        "Fixed costs": fixed_costs,
        "Total costs": total_costs,
        "Unrounded profit": profit,
        "Final profit": final_profit,
    }
    for label, amount in amounts.items():
        print(f"{label}: EUR {amount:f}")


if __name__ == "__main__":
    main()
