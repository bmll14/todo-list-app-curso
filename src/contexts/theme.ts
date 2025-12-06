import IconSun from "../assets/images/icon-sun.svg";
import IconMoon from "../assets/images/icon-moon.svg";

const themeConfig = {
    light: {
        name: "light",
        layout: {
        heroClass: "theme-light",
        bg: "bg-purple-300",
        textColor: "text-gray-600",
        icon: IconMoon,
        },
        todo: {
        bg: "bg-gray-50",
        borderColor: "border-purple-300",
        textColor: "text-navy-850",
        },
        icon: IconMoon,
    },
    dark: {
        name: "dark",
        layout: {
        heroClass: "theme-dark",
        bg: "bg-navy-950",
        textColor: "text-gray-600",
        icon: IconSun,
        },
        todo: {
        bg: "bg-navy-900",
        borderColor: "border-purple-800",
        textColor: "text-purple-300",
        },
        icon: IconSun,
    },
};

export { themeConfig };