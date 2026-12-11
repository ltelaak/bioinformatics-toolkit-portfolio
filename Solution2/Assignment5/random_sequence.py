import argparse
import random

parser = argparse.ArgumentParser()
parser.add_argument("--length", type = int, required = True)
parser.add_argument("--gc" ,  type = float, required = True)
parser.add_argument("--name", default = "seqname")

args = parser.parse_args()

l = args.length
p = args.gc

gc_count = int(round(l * p))
at_count = l - gc_count

bases = []
for b in range(gc_count):
    bases.append(random.choice(["G", "C"]))
for b in range(at_count):
    bases.append(random.choice(["A", "T"]))

random.shuffle(bases)
seq = "".join(bases)

#GC Percentage: 39.27017001277051% in Hefe

print(f">{args.name}\n{seq}")
