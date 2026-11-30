package vn.thithugphn.app;

import android.graphics.Color;
import android.os.Bundle;
import androidx.activity.EdgeToEdge;
import androidx.activity.SystemBarStyle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        // Tràn viền trên mọi phiên bản Android (không dùng API màu thanh hệ thống đã lỗi thời).
        // Nền ứng dụng tối nên biểu tượng thanh trạng thái, thanh điều hướng dùng màu sáng.
        EdgeToEdge.enable(this, SystemBarStyle.dark(Color.TRANSPARENT), SystemBarStyle.dark(Color.TRANSPARENT));
        super.onCreate(savedInstanceState);
    }
}
