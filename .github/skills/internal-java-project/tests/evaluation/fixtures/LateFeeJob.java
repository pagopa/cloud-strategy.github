package example.billing;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.Statement;
import java.time.LocalDate;
import java.time.temporal.ChronoUnit;

public class LateFeeJob {

    public void run() throws Exception {
        try (Connection db = DriverManager.getConnection(System.getenv("BILLING_DB"));
                Statement query = db.createStatement();
                ResultSet rows = query.executeQuery("select id, due_on, cents from invoice")) {
            while (rows.next()) {
                LocalDate due = rows.getDate("due_on").toLocalDate();
                long days = ChronoUnit.DAYS.between(due, LocalDate.now());
                long fee = days <= 5 ? 0 : Math.min(rows.getLong("cents") / 10, days * 50);
                System.out.println("{\"invoice\":\"" + rows.getString("id") + "\",\"fee\":" + fee + "}");
            }
        }
    }
}
