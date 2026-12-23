package period

import (
	"time"

	"git.acme.example/platform/calendar"
)

// Days reports how many calendar days the period covers. Both the first and
// the last day count. calendar.UTCDate returns midnight UTC of the given day.
func Days(from, to time.Time) int {
	start, end := calendar.UTCDate(from), calendar.UTCDate(to)
	return int(end.Sub(start).Hours() / 24)
}
