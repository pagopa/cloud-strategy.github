package example.orders;

import java.util.List;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class OrderService {

    private final OrderRepository orders;
    private final StockRepository stock;

    public OrderService(OrderRepository orders, StockRepository stock) {
        this.orders = orders;
        this.stock = stock;
    }

    public void importOrders(List<Order> batch) {
        for (Order order : batch) {
            place(order);
        }
    }

    @Transactional
    public void place(Order order) {
        orders.save(order);
        stock.reserve(order.sku(), order.quantity());
    }
}
