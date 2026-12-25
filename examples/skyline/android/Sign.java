import com.android.apksig.*; import java.io.*; import java.security.*; import java.security.cert.X509Certificate; import java.util.*;
/** java -cp apksig.jar Sign.java IN.apk OUT.apk KEYSTORE PASSWORD     aligns, signs (schemes 1 to 3) and checks the result */
public class Sign {
    public static void main(String[] a) throws Exception {
        char[] pw = a[3].toCharArray(); KeyStore k = KeyStore.getInstance("PKCS12"); try (InputStream i = new FileInputStream(a[2])) { k.load(i, pw); }
        String n = k.aliases().nextElement(); ApkSigner.SignerConfig c = new ApkSigner.SignerConfig.Builder(n, (PrivateKey) k.getKey(n, pw), List.of((X509Certificate) k.getCertificate(n))).build();
        new ApkSigner.Builder(List.of(c)).setInputApk(new File(a[0])).setOutputApk(new File(a[1])).setV1SigningEnabled(true).setV2SigningEnabled(true).setV3SigningEnabled(true).build().sign();
        ApkVerifier.Result r = new ApkVerifier.Builder(new File(a[1])).build().verify(); System.out.println("signature good: " + r.isVerified() + ", v2 " + r.isVerifiedUsingV2Scheme() + ", v3 " + r.isVerifiedUsingV3Scheme() + " " + r.getErrors()); if (!r.isVerified()) System.exit(1);
    }
}
