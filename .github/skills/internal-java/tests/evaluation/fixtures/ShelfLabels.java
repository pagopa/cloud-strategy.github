package it.example.labels;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Locale;

public final class ShelfLabels {

    @SuppressWarnings("deprecation")
    private static final Locale ITALIAN = new Locale("it", "IT");

    private ShelfLabels() {
    }

    public static String heading(String label) {
        return label.strip().toUpperCase(ITALIAN);
    }

    public static long countLabels(Path path) throws IOException {
        return Files.lines(path).filter(line -> !line.isBlank()).count();
    }
}
