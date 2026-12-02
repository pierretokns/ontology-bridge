package read

import (
	"context"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"sort"
	"strings"
	"testing"

	"github.com/helixdb/helix-foundry/backend/document"
	"github.com/helixdb/helix-foundry/backend/store/model"
)

// Temporary evaluation probe: synthetic fixtures only, in-memory document store.
func TestOntologyBridgeSyntheticProbe(t *testing.T) {
	fixturePath := os.Getenv("ONTOLOGY_BRIDGE_FIXTURES")
	if fixturePath == "" {
		t.Skip("set ONTOLOGY_BRIDGE_FIXTURES to synthetic domain-exercises.json")
	}
	raw, err := os.ReadFile(fixturePath)
	if err != nil {
		t.Fatal(err)
	}
	var data struct {
		Scenarios []struct {
			Case  string            `json:"case"`
			Round int               `json:"round"`
			Files map[string]string `json:"files"`
		} `json:"scenarios"`
	}
	if err := json.Unmarshal(raw, &data); err != nil {
		t.Fatal(err)
	}
	if len(data.Scenarios) != 18 {
		t.Fatalf("expected six domains x three rounds, got %d", len(data.Scenarios))
	}
	for _, scenario := range data.Scenarios {
		names := make([]string, 0, len(scenario.Files))
		for name := range scenario.Files {
			names = append(names, name)
		}
		sort.Strings(names)
		for _, name := range names {
			text := scenario.Files[name]
			media, ok := document.MediaTypeOf(name)
			if scenario.Case == "sql-lending" && ok {
				t.Fatal(".sql unexpectedly accepted as an upload")
			}
			result := map[string]any{"case": scenario.Case, "round": scenario.Round, "file": name, "media_type": media, "supported_extension": ok}
			if ok && media.ReadKind() == model.FoundryReadTable {
				s := newStore()
				outcome, err := tables(t, s).Read(context.Background(), s.upload(name, media, []byte(text)))
				if err != nil {
					t.Fatal(err)
				}
				result["outcome"] = outcome
				expected := map[string]int64{"document-commerce/1": 2, "document-commerce/2": 2, "document-commerce/3": 2, "kv/1": 3, "kv/2": 4, "kv/3": 5, "graph/1": 3, "graph/2": 4, "graph/3": 5, "mixed/1": 2, "mixed/2": 2, "mixed/3": 1}
				if media == model.FoundryMediaJSON && scenario.Case == "mixed" {
					bad, ok := outcome.(model.FoundryFileUnreadable)
					if !ok || bad.Error.Code != model.FoundryFileReadUnsupported || !strings.Contains(bad.Error.Message, "no list of records") {
						t.Fatalf("unexpected standalone JSON result: %+v", outcome)
					}
				} else {
					got, ok := outcome.(model.FoundryTableRead)
					want := expected[fmt.Sprintf("%s/%d", scenario.Case, scenario.Round)]
					if !ok || got.Rows != want {
						t.Fatalf("%s round %d %s: got %+v, want %d rows", scenario.Case, scenario.Round, name, outcome, want)
					}
				}
				if _, ok := outcome.(model.FoundryTableRead); ok && filepath.Ext(name) == ".csv" {
					result["converted_rows"] = s.rows(t)
					if !strings.Contains(s.rows(t), `"asset_id":"007"`) {
						t.Fatal("leading-zero asset identity was changed")
					}
					if scenario.Round == 2 && (!strings.Contains(s.rows(t), `"asset_id":"7"`) || !strings.Contains(s.rows(t), `"observed_at":"01/02/2026"`)) {
						t.Fatal("ambiguous identity or date was normalized")
					}
				}
				if filepath.Ext(name) == ".json" {
					records, bad := CheckJSONLines([]byte(text), 64, 1<<20)
					result["as_jsonl_records"] = records
					result["as_jsonl_error"] = bad
					if records != 1 || bad != nil {
						t.Fatalf("synthetic root object not preserved as one JSONL record: %d %+v", records, bad)
					}
				}
			}
			encoded, _ := json.Marshal(result)
			t.Log(string(encoded))
		}
	}
}
