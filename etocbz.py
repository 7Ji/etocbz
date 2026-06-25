import argparse
import logging
import pathlib
import re
import shutil
import sys
import zipfile


pattern_gallery = re.compile(r"([1-9]\d*)-.+")
pattern_pic = re.compile(r"\d{8}")
name_comic_info_xml = "ComicInfo.xml"
name_dot_ehviewer = ".ehviewer"
suffix_cbz = ".cbz"

logger = logging.getLogger("etocbz")

def convert_all(path_input: pathlib.Path, path_output: pathlib.Path):
    if path_output.exists():
        raise FileExistsError("Refuse to work on existing target")
    ids_gallery = []
    map_id_name_gallery: dict[int, str] = {}
    for entry in path_input.iterdir():
        if not entry.is_dir(follow_symlinks=False):
            logger.warning(f"Skipped non-folder {entry.name}")
            continue
        matched = pattern_gallery.fullmatch(entry.name)
        if matched is None:
            logger.warning(f"Skipped non-gallery {entry.name}")
            continue
        id_gallery = int(matched[1])
        if id_gallery in map_id_name_gallery:
            raise FileExistsError(f"Duplicated gallery ID {id_gallery}")
        map_id_name_gallery[id_gallery] = entry.name
        ids_gallery.append(id_gallery)
    path_output.mkdir(parents=True, exist_ok=False)
    path_output.joinpath(".nomedia").touch(exist_ok=False)
    for id_gallery in sorted(ids_gallery):
        name_gallery = map_id_name_gallery.pop(id_gallery)
        path_input_gallery = path_input.joinpath(name_gallery)
        ids_pic = []
        map_id_size_name_pic: dict[int, tuple[int, str]] = {}
        has_comic_info_xml = False
        has_dot_ehviewer = False
        has_cbz = False
        name_thumb = None
        for entry in path_input_gallery.iterdir():
            if not entry.is_file():
                logger.warning(f"Skipped non-file {name_gallery}/{entry}.name")
                continue
            if entry.name == ".thumb":
                continue
            if not has_comic_info_xml and entry.name == name_comic_info_xml:
                has_comic_info_xml = True
                continue
            if not has_dot_ehviewer and entry.name == name_dot_ehviewer:
                has_dot_ehviewer = True
                continue
            if entry.stem == "thumb":
                if name_thumb is None:
                    name_thumb = entry.name
                    continue
                raise FileExistsError(
                    f"Multiple thumbnail: {name_thumb} vs {entry.name}")
            if entry.suffix == suffix_cbz:
                has_cbz = True
                break
            if not pattern_pic.fullmatch(entry.stem):
                raise NotImplementedError(f"Unrecognized file {entry.name}")
            id_pic = int(entry.stem)
            size_pic_this = entry.stat().st_size
            if id_pic in map_id_size_name_pic:
                size_pic_old = map_id_size_name_pic[id_pic][0]
                if size_pic_this < size_pic_old:
                    continue
                elif size_pic_this == size_pic_old:
                    raise FileExistsError(
                        f"Duplicated same-size pic {id_gallery}/{id_pic}")
            else:
                ids_pic.append(id_pic)
            map_id_size_name_pic[id_pic] = (entry.stat().st_size, entry.name)
        path_output_gallery = path_output.joinpath(name_gallery)
        path_output_gallery.mkdir()
        if has_cbz:
            logger.warning(f"Already cbz {name_gallery}, simply copy")
            shutil.copytree(path_input_gallery, path_output_gallery)
            continue
        names_file = []
        for id_pic in sorted(ids_pic):
            names_file.append(map_id_size_name_pic[id_pic][1])
        names_plain = []
        if has_comic_info_xml:
            names_plain.append(name_comic_info_xml)
            names_file.append(name_comic_info_xml)
        names_file = sorted(names_file)
        if has_dot_ehviewer:
            names_plain.append(name_dot_ehviewer)
        if name_thumb:
            names_plain.append(name_thumb)
        else:
            name_thumb = map_id_size_name_pic[1][1]
            shutil.copyfile(
                path_input_gallery.joinpath(name_thumb),
                path_output_gallery.joinpath(
                    f"thumb.{name_thumb.rsplit('.', 1)[-1]}"),
            )
        for name_plain in names_plain:
            shutil.copyfile(
                path_input_gallery.joinpath(name_plain),
                path_output_gallery.joinpath(name_plain),
            )
        path_output_cbz = path_output_gallery.joinpath(f"{id_gallery}.cbz")
        logger.info(f"CBZ => {name_gallery}")
        try:
            with zipfile.ZipFile(path_output_cbz,
                mode="w",
                compression=zipfile.ZIP_STORED,
                allowZip64=False,
                compresslevel=None
            ) as zipf:
                for name_file in names_file:
                    zipf.write(
                        path_input_gallery.joinpath(name_file), name_file)
        except zipfile.LargeZipFile:
            path_output_cbz.unlink()
            with zipfile.ZipFile(path_output_cbz,
                mode="w",
                compression=zipfile.ZIP_STORED,
                allowZip64=True,
                compresslevel=None
            ) as zipf:
                for name_file in names_file:
                    zipf.write(
                        path_input_gallery.joinpath(name_file), name_file)

if __name__ == "__main__":
    logging.basicConfig(
        stream=sys.stderr,
        level=logging.INFO,
        format=r"%(levelname)s %(message)s"
    )
    if sys.stderr.isatty():
        logging._levelToName = {
            logging.DEBUG:      '\33[37mDEBUG...\33[0m',
            logging.INFO:       '\33[36mINFO....\33[0m',
            logging.WARNING:    '\33[33mWARNING!\33[0m',
            logging.ERROR:      '\33[35mERROR!!!\33[0m',
            logging.FATAL:      '\33[31mFATAL!!!\33[0m',
            logging.NOTSET:            '........',
       }
    else:
        logging._levelToName = {
           logging.DEBUG:      'DEBUG...',
           logging.INFO:       'INFO....',
           logging.WARNING:    'WARNING!',
           logging.ERROR:      'ERROR!!!',
           logging.FATAL:      'FATAL!!!',
           logging.NOTSET:     '........',
        }
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="folder for input")
    parser.add_argument("output", help="folder for output")
    args = parser.parse_args()
    convert_all(pathlib.Path(args.input), pathlib.Path(args.output))
