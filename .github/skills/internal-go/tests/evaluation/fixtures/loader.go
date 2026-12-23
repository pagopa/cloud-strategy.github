package settings

import "os"

// Settings holds the raw content of the settings file.
type Settings struct {
	Raw []byte
}

// Exists reports whether the settings file is present.
func Exists(path string) bool {
	_, err := os.Stat(path)
	return err == nil
}
