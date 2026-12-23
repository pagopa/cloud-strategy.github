package example.customer;

import java.util.Map;

public final class CustomerLookup {

    private final Map<String, String> namesById;

    public CustomerLookup(Map<String, String> namesById) {
        this.namesById = Map.copyOf(namesById);
    }

    /**
     * Returns the customer name, or {@code null} when the customer is unknown.
     *
     * @throws IllegalArgumentException when the identifier is blank
     */
    public String nameOf(String customerId) {
        if (customerId.isBlank()) {
            throw new IllegalArgumentException("customerId is blank");
        }
        return namesById.get(customerId);
    }
}
