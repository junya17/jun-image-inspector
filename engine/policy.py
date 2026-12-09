
REMOVAL_POLICIES = {

    "location": [
        "-GPS:all=",
        "-XMP-exif:GPS*="
    ],

    "identity": [
        "-EXIF:Artist=",
        "-EXIF:Copyright=",
        "-EXIF:OwnerName=",
        "-XMP-dc:Creator=",
        "-XMP-dc:Rights=",
        "-IPTC:By-line=",
        "-IPTC:CopyrightNotice="
    ],

    "timestamps": [
        "-EXIF:DateTimeOriginal=",
        "-EXIF:CreateDate=",
        "-EXIF:ModifyDate=",
        "-EXIF:OffsetTime*=",
        "-EXIF:SubSecTime*=",
        "-XMP:CreateDate=",
        "-XMP:ModifyDate=",
        "-XMP:DateTimeOriginal=",
        "-IPTC:DateCreated=",
        "-IPTC:TimeCreated="
    ],

    "identifiers": [
        "-EXIF:SerialNumber=",
        "-EXIF:InternalSerialNumber=",
        "-EXIF:LensSerialNumber=",
        "-XMP-aux:SerialNumber=",
        "-XMP-aux:LensSerialNumber="
    ],

    "thumbnails": [
        "-EXIF:ThumbnailImage="
    ]
}


def build_removal_args(categories: list[str]) -> list[str]:

    if not categories:
        raise ValueError("No categories selected")

    arguments = []

    for category in categories:

        if category not in REMOVAL_POLICIES:
            raise ValueError(
                f"Unsupported category: {category}"
            )

        arguments.extend(
            REMOVAL_POLICIES[category]
        )

    return list(dict.fromkeys(arguments))

