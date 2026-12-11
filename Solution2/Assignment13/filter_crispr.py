#!/usr/bin/python3
import argparse
import os

parser = argparse.ArgumentParser()
parser.add_argument("--sam", required=True, type=argparse.FileType("r"))
parser.add_argument("--no-off-targets", type=argparse.FileType("w"), required=True)
parser.add_argument("--with-mismatch", type=argparse.FileType("w"), required=True)
args = parser.parse_args()

def parse_md(md_value):
    mismatch_positions = {}
    pos = 0

    curr_char = ''
    for char in md_value:
        if char.isdigit():
            curr_char += char
        else:
            pos += int(curr_char)
            mismatch_positions[pos] = char
            pos += 1
            curr_char = ''       
    return mismatch_positions

def write_fasta(outfile, name, sequence):
    outfile.write(f">{name}\n{sequence}\n")


for line in args.sam:
    if line.startswith("@"):
        continue
    line_list = line.strip().split("\t")
    name = line_list[0]
    flag = int(line_list[1])
    sequence = line_list[9]
    tag_list = line_list[11:]
    md_tag = None
    for tag in tag_list:
        if tag.startswith("MD:Z:"):
            md_tag = tag.split(":")[2]
            break

    if flag == 4:
        write_fasta(args.no_off_targets, name, sequence)
        continue

    if md_tag:
        positions = parse_md(md_tag).keys()
        # if flag == 0:
        if 21 in positions or 22 in positions:
            write_fasta(args.with_mismatch, name, sequence)
        # elif flag == 16:
        #     if 0 in positions or 1 in positions:
        #         write_fasta(args.with_mismatch, name, sequence)

        # if flag & 16:
        #     # SAM ist RC des originals → CC am Anfang kommt vom originalen GG-Ende → {0,1}
        #     if sequence.startswith('CC'):
        #         gg_pos = {0, 1}
        #     elif sequence.endswith('GG'):
        #         gg_pos = {len(sequence)-2, len(sequence)-1}
        #     else:
        #         gg_pos = set()
        # else:
        #     # SAM ist der originale Guide → GG am Ende ist das PAM → {len-2, len-1}
        #     if sequence.endswith('GG'):
        #         gg_pos = {len(sequence)-2, len(sequence)-1}
        #     elif sequence.startswith('CC'):
        #         gg_pos = {0, 1}
        #     else:
        #         gg_pos = set()
        # has_mismatch = False
        # for pos in gg_pos:
        #     if pos in positions:
        #         has_mismatch = True
        #           break
        # if has_mismatch:
        #     write_fasta(args.with_mismatch, name, sequence)
