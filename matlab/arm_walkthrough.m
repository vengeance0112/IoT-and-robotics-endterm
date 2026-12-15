function arm_walkthrough()
% Show three level-palm poses. Dimensions match the ROS robot in metres.
targets = [0.40 0.00 0.20; 0.46 0.00 0.145; 0.43 0.00 0.26];
labels = {'Ready', 'Grip', 'Lift'};
shoulder = [0.105 0 0.276];
upper = 0.18;
forearm = 0.16;
gripOffset = 0.073;

figure('Name', 'STET302 arm kinematics', 'Theme', 'light', 'Color', 'w');
layout = tiledlayout(1, 3, 'TileSpacing', 'compact');
title(layout, 'Level-palm arm poses');

for i = 1:size(targets, 1)
    target = targets(i, :);
    delta = target - shoulder;
    yaw = atan2(delta(2), delta(1));
    reach = hypot(delta(1), delta(2)) - gripOffset;
    down = -delta(3);
    cosine = (reach^2 + down^2 - upper^2 - forearm^2) / (2 * upper * forearm);
    assert(abs(cosine) <= 1, 'Target is outside reach.');
    elbow = acos(cosine);
    pitch = atan2(down, reach) - atan2(forearm*sin(elbow), upper + forearm*cos(elbow));
    wrist = -pitch-elbow;
    direction = [cos(yaw) sin(yaw) 0];
    vertical = [0 0 1];
    corner = shoulder + upper*(cos(pitch)*direction - sin(pitch)*vertical);
    palm = corner + forearm*(cos(pitch+elbow)*direction - sin(pitch+elbow)*vertical);
    tip = palm + gripOffset*direction;
    assert(norm(tip-target) < 1e-8, 'Forward and inverse kinematics disagree.');
    points = [shoulder; corner; palm; tip];

    nexttile;
    hold on;
    plot([0 0.185], [0.11 0.11], 'k', 'LineWidth', 4);
    plot(points(:,1), points(:,3), 'o-', 'Color', [0.09 0.32 0.55], 'LineWidth', 2.5);
    scatter(target(1), target(3), 60, [0.85 0.2 0.18], 'filled');
    grid on;
    axis equal;
    xlim([0 0.54]);
    ylim([0 0.45]);
    xlabel('Forward (m)');
    ylabel('Height (m)');
    title(labels{i});
    fprintf('%s angles [yaw, shoulder, elbow, wrist] in degrees: %s\n', ...
        labels{i}, mat2str(rad2deg([yaw pitch elbow wrist]), 3));
end
end
