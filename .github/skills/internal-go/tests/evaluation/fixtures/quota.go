package quota

import (
	"fmt"
	"strconv"
)

// Store is implemented by the database client in package postgres.
type Store interface {
	Read(key string) (string, error)
	Write(key, value string) error
	Delete(key string) error
	List() ([]string, error)
	Ping() error
	Close() error
}

// Remaining returns how many requests a tenant can still make.
func Remaining(store Store, tenant string, limit int) (int, error) {
	raw, err := store.Read(tenant)
	if err == nil {
		used, _ := strconv.Atoi(raw)
		if used < limit {
			return limit - used, nil
		} else {
			return 0, nil
		}
	} else {
		return 0, fmt.Errorf("quota lookup failed")
	}
}
