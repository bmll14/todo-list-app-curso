import { createContext, useState } from 'react'
import { themeConfig } from './theme';

type ThemeName = 'light' | 'dark';

interface ThemeContextType {
    theme: typeof themeConfig.dark;
    toggleTheme: () => void;
}

export const ThemeContext = createContext<ThemeContextType | undefined>(undefined);

interface ThemeProviderProps {
    children: React.ReactNode;
}

export const ThemeProvider = ({ children }: ThemeProviderProps) => {
    const [themeMode, setThemeMode] = useState<ThemeName>('dark');

    const toggleTheme = () => {
        setThemeMode((prevTheme) => (prevTheme === 'dark' ? 'light' : 'dark'));
    }

    return (
        <ThemeContext.Provider value={{ theme: themeConfig[themeMode], toggleTheme }}>
            {children}
        </ThemeContext.Provider>
    );
}