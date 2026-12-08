#!/usr/bin/env python3
import argparse
import json
import shutil
import subprocess
from pathlib import Path

MAGIC = {b"\xfe\xed\xfa\xcf", b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe", b"\xbe\xba\xfe\xca"}


def run(*args):
    subprocess.run(args, check=True)


def main():
    parser = argparse.ArgumentParser(description="在本机签名、公证并生成 Mac DMG")
    parser.add_argument("archive", type=Path)
    parser.add_argument("--identity", required=True)
    parser.add_argument("--keychain-profile", required=True)
    args = parser.parse_args()
    workspace = args.archive.parent / (args.archive.stem + "-signed")
    if workspace.exists():
        shutil.rmtree(workspace)
    workspace.mkdir()
    run("ditto", "-x", "-k", str(args.archive), str(workspace))
    app = workspace / "tmux Image Paste.app"
    for path in app.rglob("*"):
        if path.is_symlink() or not path.is_file():
            continue
        with path.open("rb") as file:
            magic = file.read(4)
        if magic in MAGIC:
            run(
                "codesign",
                "--force",
                "--options",
                "runtime",
                "--timestamp",
                "--sign",
                args.identity,
                str(path),
            )
    frameworks = sorted(app.rglob("*.framework"), key=lambda p: len(p.parts), reverse=True)
    for framework in frameworks:
        run(
            "codesign",
            "--force",
            "--options",
            "runtime",
            "--timestamp",
            "--sign",
            args.identity,
            str(framework),
        )
    run(
        "codesign",
        "--force",
        "--options",
        "runtime",
        "--timestamp",
        "--sign",
        args.identity,
        str(app),
    )
    run("codesign", "--verify", "--deep", "--strict", str(app))
    submission = workspace / "notarize.zip"
    run("ditto", "-c", "-k", "--keepParent", str(app), str(submission))
    result = subprocess.run(
        [
            "xcrun",
            "notarytool",
            "submit",
            str(submission),
            "--keychain-profile",
            args.keychain_profile,
            "--wait",
            "--timeout",
            "20m",
            "--output-format",
            "json",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    report = json.loads(result.stdout)
    (workspace / "notary-result.json").write_text(result.stdout)
    if report.get("status") != "Accepted":
        run(
            "xcrun",
            "notarytool",
            "log",
            report["id"],
            "--keychain-profile",
            args.keychain_profile,
            str(workspace / "notary-log.json"),
        )
        raise SystemExit("Apple 公证未通过，请查看本地公证日志；未生成发行包。")
    run("xcrun", "stapler", "staple", str(app))
    staging = workspace / "disk"
    staging.mkdir()
    run("ditto", str(app), str(staging / app.name))
    (staging / "Applications").symlink_to("/Applications")
    dmg = args.archive.with_suffix(".dmg")
    run(
        "hdiutil",
        "create",
        "-ov",
        "-volname",
        "tmux Image Paste",
        "-srcfolder",
        str(staging),
        "-format",
        "UDZO",
        str(dmg),
    )
    run("codesign", "--force", "--timestamp", "--sign", args.identity, str(dmg))
    disk_result = subprocess.run(
        [
            "xcrun",
            "notarytool",
            "submit",
            str(dmg),
            "--keychain-profile",
            args.keychain_profile,
            "--wait",
            "--timeout",
            "20m",
            "--output-format",
            "json",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    disk_report = json.loads(disk_result.stdout)
    (workspace / "disk-notary-result.json").write_text(disk_result.stdout)
    if disk_report.get("status") != "Accepted":
        run(
            "xcrun",
            "notarytool",
            "log",
            disk_report["id"],
            "--keychain-profile",
            args.keychain_profile,
            str(workspace / "disk-notary-log.json"),
        )
        raise SystemExit("磁盘映像公证未通过，未生成可发行安装包。")
    run("xcrun", "stapler", "staple", str(dmg))
    run("xcrun", "stapler", "validate", str(dmg))
    run("xcrun", "stapler", "validate", str(app))
    run("spctl", "--assess", "--type", "execute", "--verbose", str(app))
    print(f"已生成签名和公证的安装包：{dmg}")


if __name__ == "__main__":
    main()
