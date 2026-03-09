import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  Alert,
  KeyboardAvoidingView,
  Platform,
  ActivityIndicator,
  Keyboard,
  TouchableWithoutFeedback,
  useColorScheme
} from 'react-native';
import { useRouter } from 'expo-router';
import * as LocalAuthentication from 'expo-local-authentication';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { LinearGradient } from 'expo-linear-gradient';
import { Ionicons } from '@expo/vector-icons';
import Animated, {
  FadeInDown,
  FadeInUp,
  useSharedValue,
  useAnimatedStyle,
  withTiming,
  withSpring,
  withRepeat,
  withSequence,
} from 'react-native-reanimated';
import API_URL from '../services/api';

export default function LoginScreen() {
  const router = useRouter();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isBiometricSupported, setIsBiometricSupported] = useState(false);
  const [hasLoggedInBefore, setHasLoggedInBefore] = useState(false);
  const [isAuthenticating, setIsAuthenticating] = useState(false);
  const [showPassword, setShowPassword] = useState(false);

  const colorScheme = useColorScheme();
  const isDark = colorScheme === "dark";

  const theme = {
    bgGradientStart: isDark ? "#020617" : "#E0F2FE",
    bgGradientEnd: isDark ? "#0F172A" : "#F0F9FF",
    glassTint: isDark ? "dark" : "light" as "dark" | "light" | "default",
    glassIntensity: isDark ? 40 : 70,
    textPrimary: isDark ? "#F8FAFC" : "#0F172A",
    textSecondary: isDark ? "#94A3B8" : "#64748B",
    glassBorder: isDark ? "rgba(255,255,255,0.1)" : "rgba(255,255,255,0.7)",
    glassBg: isDark ? "rgba(30, 41, 59, 0.6)" : "rgba(255, 255, 255, 0.6)",
    iconColor: isDark ? "#38BDF8" : "#0EA5E9",
    primary: "#0EA5E9",
    success: "#10B981",
  };

  // Animation values
  const buttonScale = useSharedValue(1);
  const fingerprintOpacity = useSharedValue(0.7);

  useEffect(() => {
    checkBiometricSupport();
    checkIfLoggedInBefore();

    // Pulsing effect for biometric icon
    fingerprintOpacity.value = withRepeat(
      withSequence(
        withTiming(1, { duration: 1000 }),
        withTiming(0.5, { duration: 1000 })
      ),
      -1,
      true
    );
  }, []);

  const checkBiometricSupport = async () => {
    const compatible = await LocalAuthentication.hasHardwareAsync();
    const enrolled = await LocalAuthentication.isEnrolledAsync();
    setIsBiometricSupported(compatible && enrolled);
  };

  const checkIfLoggedInBefore = async () => {
    try {
      const loggedInStatus = await AsyncStorage.getItem('hasLoggedInBefore');
      if (loggedInStatus === 'true') {
        setHasLoggedInBefore(true);
      }
    } catch (e) {
      console.error('Failed to load login status from storage', e);
    }
  };

const handleBiometricAuth = async () => {
  try {
    setIsAuthenticating(true);

    const result = await LocalAuthentication.authenticateAsync({
      promptMessage: "Login to CLUE CARE",
      fallbackLabel: "Use Password",
      cancelLabel: "Cancel",
      disableDeviceFallback: false,
    });

    if (result.success) {

      const token = await AsyncStorage.getItem("token");
      const user = await AsyncStorage.getItem("user");

      if (!token || !user) {
        Alert.alert("Session Expired", "Please login using email and password first.");
        return;
      }

      router.replace("/patient/patientdashboard");

    } else {
      if (result.error !== "user_cancel") {
        Alert.alert("Authentication Failed", "Please try again or use your password.");
      }
    }

  } catch (error) {
    console.error(error);
    Alert.alert("Error", "An unexpected error occurred during authentication.");
  } finally {
    setIsAuthenticating(false);
  }
};

const handleManualLogin = async () => {
  try {
    const response = await fetch(`${API_URL}api/auth/login`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        role: "patient",
        email,
        password,
      }),
    });

    const data = await response.json();

    if (response.ok) {

      if (data.token) {
        await AsyncStorage.setItem("token", data.token);
        await AsyncStorage.setItem("user", JSON.stringify(data));
      }

      router.replace("/patient/patientdashboard");

    } else {
      Alert.alert("Login Failed", data.error || "Invalid credentials");
    }

  } catch (error) {
    console.log("Login error:", error);
  }
};

  const animatedButtonProps = useAnimatedStyle(() => {
    return {
      transform: [{ scale: buttonScale.value }],
    };
  });

  const animatedFingerprint = useAnimatedStyle(() => {
    return {
      opacity: fingerprintOpacity.value,
    };
  });

  return (
    <TouchableWithoutFeedback onPress={Keyboard.dismiss}>
      <KeyboardAvoidingView
        style={styles.container}
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
      >
        <LinearGradient
          colors={[theme.bgGradientStart, theme.bgGradientEnd]}
          style={StyleSheet.absoluteFillObject}
          start={{ x: 0, y: 0 }}
          end={{ x: 0, y: 1 }}
        />

        <View style={styles.content}>
          <Animated.View entering={FadeInDown.duration(1000).springify()}>
            <View style={styles.headerContainer}>
              <View style={[styles.iconContainer, { backgroundColor: isDark ? 'rgba(14, 165, 233, 0.1)' : 'rgba(14, 165, 233, 0.2)', borderColor: isDark ? 'rgba(14, 165, 233, 0.3)' : 'rgba(14, 165, 233, 0.4)' }]}>
                <Ionicons name="medical" size={48} color={theme.primary} />
              </View>
              <Text style={[styles.title, { color: theme.textPrimary }]}>Welcome Back</Text>
              <Text style={[styles.subtitle, { color: theme.textSecondary }]}>Enter your details to securely access your health portal.</Text>
            </View>
          </Animated.View>

          <Animated.View
            entering={FadeInUp.delay(300).duration(1000).springify()}
            style={[styles.card, { backgroundColor: theme.glassBg, borderColor: theme.glassBorder }]}
          >
            <View style={[styles.inputContainer, { backgroundColor: isDark ? 'rgba(255, 255, 255, 0.05)' : 'rgba(0, 0, 0, 0.03)', borderColor: theme.glassBorder }]}>
              <Ionicons name="mail-outline" size={20} color={theme.textSecondary} style={styles.inputIcon} />
              <TextInput
                style={[styles.input, { color: theme.textPrimary }]}
                placeholder="Email Address"
                placeholderTextColor={theme.textSecondary}
                value={email}
                onChangeText={setEmail}
                keyboardType="email-address"
                autoCapitalize="none"
                autoComplete="email"
              />
            </View>

            <View style={[styles.inputContainer, { backgroundColor: isDark ? 'rgba(255, 255, 255, 0.05)' : 'rgba(0, 0, 0, 0.03)', borderColor: theme.glassBorder }]}>
              <Ionicons name="lock-closed-outline" size={20} color={theme.textSecondary} style={styles.inputIcon} />
              <TextInput
                style={[styles.input, { color: theme.textPrimary }]}
                placeholder="Password"
                placeholderTextColor={theme.textSecondary}
                value={password}
                onChangeText={setPassword}
                secureTextEntry={!showPassword}
                autoCapitalize="none"
              />
              <TouchableOpacity onPress={() => setShowPassword(!showPassword)}>
                <Ionicons
                  name={showPassword ? "eye-outline" : "eye-off-outline"}
                  size={20}
                  color={theme.textSecondary}
                />
              </TouchableOpacity>
            </View>

            {/* <TouchableOpacity style={styles.forgotPassword}>
              <Text style={[styles.forgotPasswordText, { color: theme.primary }]}>Forgot Password?</Text>
            </TouchableOpacity> */}

            <TouchableOpacity
              onPressIn={() => { buttonScale.value = withSpring(0.95); }}
              onPressOut={() => { buttonScale.value = withSpring(1); }}
              onPress={handleManualLogin}
              activeOpacity={0.8}
              style={{ width: '100%' }}
              disabled={isAuthenticating}
            >
              <Animated.View style={[styles.loginButton, animatedButtonProps]}>
                <LinearGradient
                  colors={[theme.primary, theme.iconColor]}
                  start={{ x: 0, y: 0 }}
                  end={{ x: 1, y: 0 }}
                  style={styles.loginButtonGradient}
                >
                  {isAuthenticating ? (
                    <ActivityIndicator color="#ffffff" />
                  ) : (
                    <Text style={styles.loginButtonText}>Sign In</Text>
                  )}
                </LinearGradient>
              </Animated.View>
            </TouchableOpacity>

            {isBiometricSupported && hasLoggedInBefore && (
              <Animated.View entering={FadeInUp.delay(600).duration(1000).springify()} style={{ width: '100%' }}>
                <View style={styles.dividerContainer}>
                  <View style={[styles.divider, { backgroundColor: theme.glassBorder }]} />
                  <Text style={[styles.dividerText, { color: theme.textSecondary }]}>OR</Text>
                  <View style={[styles.divider, { backgroundColor: theme.glassBorder }]} />
                </View>

                <TouchableOpacity
                  style={[styles.biometricButton, { backgroundColor: isDark ? 'rgba(14, 165, 233, 0.05)' : 'rgba(14, 165, 233, 0.1)', borderColor: isDark ? 'rgba(14, 165, 233, 0.2)' : 'rgba(14, 165, 233, 0.3)' }]}
                  onPress={handleBiometricAuth}
                  disabled={isAuthenticating}
                >
                  {isAuthenticating ? (
                    <ActivityIndicator color={theme.primary} />
                  ) : (
                    <Animated.View style={[styles.biometricContent, animatedFingerprint]}>
                      <Ionicons name="finger-print" size={40} color={theme.primary} />
                      <Text style={[styles.biometricText, { color: theme.textPrimary }]}>Login with Biometrics</Text>
                    </Animated.View>
                  )}
                </TouchableOpacity>
              </Animated.View>
            )}
          </Animated.View>

          {/* <Animated.View entering={FadeInUp.delay(900).duration(1000).springify()} style={styles.footerContainer}>
            <Text style={[styles.footerText, { color: theme.textSecondary }]}>Don't have an account? </Text>
            <TouchableOpacity>
              <Text style={[styles.signUpText, { color: theme.primary }]}>Sign Up</Text>
            </TouchableOpacity>
          </Animated.View> */}
        </View>
      </KeyboardAvoidingView>
    </TouchableWithoutFeedback>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  content: {
    flex: 1,
    paddingHorizontal: 24,
    justifyContent: 'center',
  },
  headerContainer: {
    alignItems: 'center',
    marginBottom: 40,
  },
  iconContainer: {
    width: 80,
    height: 80,
    borderRadius: 40,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 20,
    borderWidth: 1,
  },
  title: {
    fontSize: 32,
    fontWeight: 'bold',
    fontFamily: 'Inter-SemiBold',
    marginBottom: 8,
  },
  subtitle: {
    fontSize: 16,
    fontFamily: 'Inter-Regular',
    textAlign: 'center',
    paddingHorizontal: 20,
    lineHeight: 24,
  },
  card: {
    borderRadius: 24,
    padding: 24,
    borderWidth: 1,
    alignItems: 'center',
    width: '100%',
  },
  inputContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    borderRadius: 16,
    paddingHorizontal: 16,
    marginBottom: 16,
    height: 56,
    borderWidth: 1,
    width: '100%',
  },
  inputIcon: {
    marginRight: 12,
  },
  input: {
    flex: 1,
    fontSize: 16,
    fontFamily: 'Inter-Regular',
    height: '100%',
  },
  forgotPassword: {
    alignSelf: 'flex-end',
    marginBottom: 24,
  },
  forgotPasswordText: {
    fontFamily: 'Inter-Regular',
    fontSize: 14,
  },
  loginButton: {
    width: '100%',
    height: 56,
    borderRadius: 16,
    overflow: 'hidden',
    shadowColor: '#0EA5E9',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 5,
  },
  loginButtonGradient: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  loginButtonText: {
    color: '#ffffff',
    fontSize: 18,
    fontWeight: 'bold',
    fontFamily: 'Inter-SemiBold',
  },
  dividerContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginVertical: 24,
    width: '100%',
  },
  divider: {
    flex: 1,
    height: 1,
  },
  dividerText: {
    marginHorizontal: 16,
    fontFamily: 'Inter-Regular',
  },
  biometricButton: {
    alignItems: 'center',
    justifyContent: 'center',
    padding: 16,
    borderRadius: 20,
    borderWidth: 1,
    width: '100%',
  },
  biometricContent: {
    alignItems: 'center',
  },
  biometricText: {
    marginTop: 12,
    fontFamily: 'Inter-Regular',
    fontSize: 14,
  },
  footerContainer: {
    flexDirection: 'row',
    justifyContent: 'center',
    marginTop: 32,
  },
  footerText: {
    fontFamily: 'Inter-Regular',
    fontSize: 15,
  },
  signUpText: {
    fontFamily: 'Inter-SemiBold',
    fontSize: 15,
    fontWeight: '600',
  },
});
