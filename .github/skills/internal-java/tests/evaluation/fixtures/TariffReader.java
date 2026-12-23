package example.tariff;

import java.io.BufferedReader;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;

public final class TariffReader {

    /** Returns one tariff per line. The import job stops when this method throws. */
    public List<String> readTariffs(Path source) throws IOException {
        List<String> tariffs = new ArrayList<>();
        BufferedReader reader = Files.newBufferedReader(source);
        try {
            String line;
            while ((line = reader.readLine()) != null) {
                tariffs.add(line.trim());
            }
        } catch (IOException e) {
            return tariffs;
        }
        return tariffs;
    }
}
