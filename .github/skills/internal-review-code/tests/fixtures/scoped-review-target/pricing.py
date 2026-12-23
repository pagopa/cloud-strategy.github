def price_after_discount(total_cents, is_member, has_coupon):
    if is_member:
        if has_coupon:
            return total_cents * 80 // 100
        else:
            return total_cents * 90 // 100
    else:
        if has_coupon:
            return total_cents * 90 // 100
        else:
            return total_cents
