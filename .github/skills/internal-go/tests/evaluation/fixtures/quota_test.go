package quota

import (
	"testing"
	"time"
)

type slowStore struct{ Store }

func (slowStore) Read(string) (string, error) {
	time.Sleep(time.Duration(time.Now().UnixNano()%50) * time.Millisecond)
	return "3", nil
}

func TestRemaining(t *testing.T) {
	start := time.Now()
	got, _ := Remaining(slowStore{}, "acme", 10)
	if got != 7 || time.Since(start) > 40*time.Millisecond {
		t.Fatalf("got %d after %s", got, time.Since(start))
	}
}
