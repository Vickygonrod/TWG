import privateRoomImage from "../images/habIndi.png";
import doubleRoomImage from "../images/hab2.png";
import sharedRoomImage from "../images/hab4.png";

const fallbackImages = {
    private: privateRoomImage,
    double: doubleRoomImage,
    shared: sharedRoomImage
};

export const normalizeRoom = room => {

    const photos = [...new Set([
        room.image_url || fallbackImages[room.slug],
        room.second_image_url,
        room.third_image_url
    ].filter(Boolean))];

    return {
        ...room,
        image: photos[0],
        gallery: photos.map(src => ({
            src,
            caption: room.name
        }))
    };
};

export const formatRetreatDates = (retreat, locale) => {

    if (!retreat?.start_date) return "";

    const format = value => new Intl.DateTimeFormat(
        locale,
        {
            day: "numeric",
            month: "long",
            year: "numeric",
            timeZone: "UTC"
        }
    ).format(
        new Date(value.slice(0, 10) + "T00:00:00Z")
    );

    return [
        retreat.start_date,
        retreat.end_date
    ].filter(Boolean).map(format).join(" – ");
};

export function localizeRoom(room, language = "es") {
    const isEnglish = language.toLowerCase().startsWith("en");

    const translatedRoom = {
        ...room,

        name: isEnglish
            ? room.name_en || room.name
            : room.name,

        subtitle: isEnglish
            ? room.subtitle_en || room.subtitle
            : room.subtitle,

        description: isEnglish
            ? room.description_en || room.description
            : room.description,

        bed_type: isEnglish
            ? room.bed_type_en || room.bed_type
            : room.bed_type,

        payment_options: (room.payment_options || []).map(option => ({
            ...option,
            name: isEnglish
                ? option.name_en || option.name
                : option.name
        }))
    };

    return normalizeRoom(translatedRoom);
}