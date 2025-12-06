import argparse
import random
import sys
from pathlib import Path


def read_names_from_xlsx(path: Path):
	try:
		from openpyxl import load_workbook
	except Exception:
		print("Chybí knihovna 'openpyxl'. Nainstalujte ji: pip install openpyxl", file=sys.stderr)
		raise

	if not path.exists():
		raise FileNotFoundError(f"Soubor nenalezen: {path}")

	wb = load_workbook(filename=str(path), read_only=True, data_only=True)
	ws = wb[wb.sheetnames[0]]

	names = []
	rows = ws.iter_rows(values_only=True)
	try:
		first = next(rows)
	except StopIteration:
		return []

	# Rozhodne, zda je první řádek hlavička podle běžných názvů sloupců
	header_labels = {str(x).strip().lower() for x in first if x is not None}
	is_header = any(h in header_labels for h in ("jmeno", "Jmeno", "prijmeni", "Prijmeni", "příjmení"))

	if not is_header:
		# považovat první řádek za data
		rows_to_iter = [first]
		rows_to_iter.extend(rows)
	else:
		rows_to_iter = rows

	for row in rows_to_iter:
		if not row:
			continue
		# vezmeme první dva sloupce jako jméno a příjmení
		fname = row[0] if len(row) > 0 else None
		lname = row[1] if len(row) > 1 else None
		if fname is None and lname is None:
			continue
		fname_s = str(fname).strip() if fname is not None else ""
		lname_s = str(lname).strip() if lname is not None else ""
		full = (fname_s + " " + lname_s).strip()
		if full:
			names.append(full)

	return names


def chunk_by_size(seq, size):
	for i in range(0, len(seq), size):
		yield seq[i : i + size]


def distribute_into_groups(names, size=None, groups=None):
	if size is None and groups is None:
		raise ValueError("size or groups must be provided")

	random.shuffle(names)
	if size is not None:
		return list(chunk_by_size(names, size))

	# rozdělí do `groups` skupin co nejrovnoměrněji
	g = groups
	base = len(names) // g
	rem = len(names) % g
	out = []
	idx = 0
	for i in range(g):
		this_size = base + (1 if i < rem else 0)
		out.append(names[idx : idx + this_size])
		idx += this_size
	return out


def main():
	parser = argparse.ArgumentParser(description="Rozdělí žáky náhodně do skupin podle velikosti nebo počtu skupin.")
	parser.add_argument("--size", "-s", type=int, help="počet žáků ve skupině (např. 4)")
	parser.add_argument("--groups", "-g", type=int, help="počet skupin (alternativa k --size)")
	parser.add_argument("--file", "-f", type=str, default="seznam-zaku.xlsx", help="cesta k souboru .xlsx (výchozí: seznam-zaku.xlsx)")

	args = parser.parse_args()

	# Pokud nebyl zadán parametr --size ani --groups, zeptej se přes stdin
	if args.size is None and args.groups is None:
		try:
			val = input("Zadejte počet žáků ve skupině (nebo 'g:<pocet_skupin>' pro počet skupin): ").strip()
		except EOFError:
			print("Nebyl zadán parametr --size ani --groups a standardní vstup není dostupný.", file=sys.stderr)
			sys.exit(1)

		if val.lower().startswith("g:"):
			try:
				args.groups = int(val.split(":", 1)[1].strip())
			except Exception:
				print("Neplatný formát počtu skupin.", file=sys.stderr)
				sys.exit(1)
		else:
			try:
				args.size = int(val)
			except Exception:
				print("Neplatný formát velikosti skupiny.", file=sys.stderr)
				sys.exit(1)

	path = Path(args.file)
	try:
		names = read_names_from_xlsx(path)
	except FileNotFoundError:
		print(f"Soubor '{path}' nebyl nalezen. Uložte žáky do souboru .xlsx a zkuste znovu.")
		sys.exit(2)
	except Exception:
		print("Chyba při načítání Excel souboru. Ujistěte se, že máte nainstalovaný modul openpyxl.")
		sys.exit(3)

	if not names:
		print("V souboru nebyla nalezena žádná jména.")
		sys.exit(4)

	groups = distribute_into_groups(names, size=args.size, groups=args.groups)

	for i, g in enumerate(groups, start=1):
		print(f"Skupina {i} ({len(g)}):")
		for member in g:
			print("  - ", member)
		print()


if __name__ == "__main__":
	main()

